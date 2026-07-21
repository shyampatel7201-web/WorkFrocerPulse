from dataclasses import dataclass, field
from datetime import datetime

import pandas as pd

from app.config import DEFAULT_HOURS_PER_DAY, DEFAULT_WORKING_DAYS_PER_MONTH
from app.pipeline.normalize_activity import normalize_activity_rows
from app.pipeline.normalize_employees import normalize_employee_records


@dataclass
class NormalizedDataset:
    activity: pd.DataFrame
    employees: pd.DataFrame
    resolved_employee_conflicts: list[dict]
    employees_missing_from_hrms: list[str] = field(default_factory=list)  # e.g. E013
    employees_with_no_activity: list[str] = field(default_factory=list)  # e.g. E099


def _hours_between(start, end) -> float | None:
    if not isinstance(start, str) or not isinstance(end, str) or not start or not end:
        return None
    try:
        t_start = datetime.strptime(start, "%H:%M")
        t_end = datetime.strptime(end, "%H:%M")
    except ValueError:
        return None
    delta_hours = (t_end - t_start).total_seconds() / 3600
    return delta_hours if delta_hours > 0 else None


def _fill_working_hours(employees_df: pd.DataFrame) -> pd.DataFrame:
    df = employees_df.copy()
    df["hours_per_day_own"] = df.apply(
        lambda r: _hours_between(r["working_hours_start"], r["working_hours_end"]), axis=1
    )

    dept_avg = df.groupby("department")["hours_per_day_own"].mean()

    def resolve(row):
        if pd.notna(row["hours_per_day_own"]):
            return row["hours_per_day_own"], "own"
        dept_value = dept_avg.get(row["department"])
        if pd.notna(dept_value):
            return dept_value, "department_default"
        return DEFAULT_HOURS_PER_DAY, "global_default"

    resolved = df.apply(resolve, axis=1, result_type="expand")
    df["hours_per_day"] = resolved[0]
    df["hours_per_day_source"] = resolved[1]
    df.drop(columns=["hours_per_day_own"], inplace=True)
    return df


def _add_derived_compensation(employees_df: pd.DataFrame) -> pd.DataFrame:
    df = employees_df.copy()
    df["monthly_inr"] = df["comp_annual_inr"].apply(lambda v: v / 12 if pd.notna(v) else None)

    def per_minute(row):
        if pd.isna(row["monthly_inr"]):
            return None
        minutes_per_month = row["hours_per_day"] * DEFAULT_WORKING_DAYS_PER_MONTH * 60
        return row["monthly_inr"] / minutes_per_month if minutes_per_month else None

    df["inr_per_minute"] = df.apply(per_minute, axis=1)
    return df


def build_normalized_dataset(raw_activity_rows: list[dict], raw_employee_records: list[dict]) -> NormalizedDataset:
    activity_df = normalize_activity_rows(raw_activity_rows)
    employees_df, resolved_conflicts = normalize_employee_records(raw_employee_records)

    active_activity = activity_df[~activity_df["is_duplicate"] & activity_df["employee_id"].notna()]
    activity_employee_ids = set(active_activity["employee_id"].unique())
    hrms_employee_ids = set(employees_df["employee_id"].unique())

    # E013-style case: appears in activity logs, absent from HRMS entirely.
    # We do not silently drop this person's activity — we synthesize a
    # placeholder record (department inferred from their own logged rows,
    # since that's real observed data) and flag has_hrms_record=False so
    # every downstream consumer can exclude them from rupee-based
    # aggregates while still counting their hours.
    missing_ids = sorted(activity_employee_ids - hrms_employee_ids)
    placeholder_records = []
    for emp_id in missing_ids:
        rows = active_activity[active_activity["employee_id"] == emp_id]
        inferred_department = rows["department"].mode().iat[0] if not rows.empty else None
        placeholder_records.append(
            {
                "employee_id": emp_id,
                "name": None,
                "department": inferred_department,
                "role": None,
                "tenure_months": None,
                "working_hours_start": None,
                "working_hours_end": None,
                "comp_annual_inr": None,
                "comp_source": None,
                "status": "unknown",
                "terminated_on": None,
                "schema_variant": "missing_from_hrms",
                "has_hrms_record": False,
            }
        )

    employees_df["has_hrms_record"] = True
    if placeholder_records:
        employees_df = pd.concat(
            [employees_df, pd.DataFrame.from_records(placeholder_records)], ignore_index=True
        )

    # E099-style case: exists in HRMS, never appears in activity logs.
    no_activity_ids = sorted(hrms_employee_ids - activity_employee_ids)
    employees_df["has_activity"] = employees_df["employee_id"].isin(activity_employee_ids)

    employees_df = _fill_working_hours(employees_df)
    employees_df = _add_derived_compensation(employees_df)

    return NormalizedDataset(
        activity=activity_df,
        employees=employees_df,
        resolved_employee_conflicts=resolved_conflicts,
        employees_missing_from_hrms=missing_ids,
        employees_with_no_activity=no_activity_ids,
    )