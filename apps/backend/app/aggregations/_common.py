import pandas as pd

from app.pipeline.join import NormalizedDataset


def clean_rows(dataset: NormalizedDataset) -> pd.DataFrame:
    """Non-duplicate rows, unattributed ("?") rows included — department is
    known on those rows even though the employee isn't, so they still
    belong in department/task/app rollups."""
    df = dataset.activity
    return df[~df["is_duplicate"]].copy()


def valid_duration_rows(dataset: NormalizedDataset) -> pd.DataFrame:
    """Clean rows further restricted to a valid, in-range duration — the
    base population for every minutes/hours/₹ sum."""
    df = clean_rows(dataset)
    return df[df["duration_valid"]].copy()


def apply_filters(df: pd.DataFrame, filters: dict | None) -> pd.DataFrame:
    if not filters:
        return df
    if filters.get("department"):
        df = df[df["department"] == filters["department"]]
    if filters.get("task_category"):
        df = df[df["task_category"] == filters["task_category"]]
    if filters.get("app_used"):
        df = df[df["app_used"] == filters["app_used"]]
    if filters.get("employee_id"):
        df = df[df["employee_id"] == filters["employee_id"].upper()]
    if filters.get("week"):
        df = df[df["week"] == filters["week"]]
    return df


def with_employee_comp(dataset: NormalizedDataset, df: pd.DataFrame) -> pd.DataFrame:
    """Left-joins each activity row to its employee's ₹/minute rate.
    Unattributed rows and rows for employees with no HRMS compensation
    record (e.g. E013) end up with inr_per_minute = NaN — callers must
    filter those out of rupee sums rather than treating NaN as zero, so
    the missing-comp case is excluded, not silently undercounted.
    """
    comp = dataset.employees[["employee_id", "role", "inr_per_minute", "has_hrms_record"]]
    return df.merge(comp, on="employee_id", how="left")


def observed_period_days(dataset: NormalizedDataset) -> int:
    dates = dataset.activity.loc[dataset.activity["date"].notna(), "date"]
    if dates.empty:
        return 1
    return (dates.max() - dates.min()).days + 1


def normalize_series(series: pd.Series) -> pd.Series:
    """Min-max normalize to [0, 1]; a constant series maps to 1.0 if the
    constant is positive, else 0.0, so a single-category dataset doesn't
    produce NaN scores."""
    lo, hi = series.min(), series.max()
    if hi - lo == 0:
        return series.apply(lambda v: 1.0 if v > 0 else 0.0)
    return (series - lo) / (hi - lo)