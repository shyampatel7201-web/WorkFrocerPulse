import re

import pandas as pd

from app.config import HOURLY_TO_ANNUAL_DAYS_PER_MONTH, HOURLY_TO_ANNUAL_HOURS_PER_DAY

_HOURS_RANGE_RE = re.compile(r"^\s*(\d{1,2}(?::\d{2})?)\s*-\s*(\d{1,2}(?::\d{2})?)\s*$")


def _to_hhmm(token: str) -> str:
    if ":" in token:
        h, m = token.split(":")
    else:
        h, m = token, "0"
    return f"{int(h):02d}:{int(m):02d}"


def _parse_working_hours(raw) -> tuple[str | None, str | None]:
    if raw is None:
        return None, None
    if isinstance(raw, dict):
        start, end = raw.get("start"), raw.get("end")
        return (start, end) if start and end else (None, None)
    if isinstance(raw, str):
        match = _HOURS_RANGE_RE.match(raw)
        if not match:
            return None, None
        return _to_hhmm(match.group(1)), _to_hhmm(match.group(2))
    return None, None


def _resolve_compensation(record: dict) -> tuple[float | None, str | None]:
    if record.get("annual_ctc_inr") is not None:
        return float(record["annual_ctc_inr"]), "annual_ctc_inr"
    if record.get("salary_LPA") is not None:
        return float(record["salary_LPA"]) * 100_000, "salary_LPA"
    if record.get("hourly_rate_inr") is not None:
        annualized = (
            float(record["hourly_rate_inr"])
            * HOURLY_TO_ANNUAL_HOURS_PER_DAY
            * HOURLY_TO_ANNUAL_DAYS_PER_MONTH
            * 12
        )
        return annualized, "hourly_rate_inr"
    meta_comp = (record.get("meta") or {}).get("compensation") or {}
    if meta_comp.get("annual") is not None:
        return float(meta_comp["annual"]), "meta.compensation.annual"
    return None, None


def _schema_variant(record: dict) -> str:
    if "EmployeeID" in record:
        return "legacy_pascal"
    if "meta" in record:
        return "nested_meta"
    return "flat_snake"


def _normalize_one(record: dict) -> dict:
    meta = record.get("meta") or {}

    employee_id = (record.get("EmployeeID") or record.get("employee_id") or "").strip().upper()
    name = record.get("Name") or record.get("name")
    department = record.get("Dept") or record.get("department") or meta.get("department")
    role = record.get("Role") or record.get("role") or meta.get("role")
    tenure_months = record.get("tenureMonths")
    if tenure_months is None:
        tenure_months = record.get("tenure_months")
    if tenure_months is None:
        tenure_months = meta.get("tenure_months")

    working_hours_raw = record.get("workingHours")
    if working_hours_raw is None:
        working_hours_raw = record.get("working_hours")
    if working_hours_raw is None:
        working_hours_raw = meta.get("working_hours")
    working_hours_start, working_hours_end = _parse_working_hours(working_hours_raw)

    comp_annual_inr, comp_source = _resolve_compensation(record)

    status = (record.get("Status") or record.get("status") or "unknown").strip().lower()
    terminated_on = record.get("terminated_on")

    return {
        "employee_id": employee_id,
        "name": name,
        "department": department.strip() if isinstance(department, str) else department,
        "role": role,
        "tenure_months": tenure_months,
        "working_hours_start": working_hours_start,
        "working_hours_end": working_hours_end,
        "comp_annual_inr": comp_annual_inr,
        "comp_source": comp_source,
        "status": status,
        "terminated_on": terminated_on,
        "schema_variant": _schema_variant(record),
    }


def normalize_employee_records(raw_records: list[dict]) -> tuple[pd.DataFrame, list[dict]]:
    """Reconciles every HRMS record into one canonical schema, then
    resolves the one known duplicate employee_id.

    Conflict-resolution rule for a duplicated employee_id: keep the record
    whose raw shape uses the newer, flat snake_case field names
    (`employee_id`/`annual_ctc_inr`/...) over one using the legacy
    PascalCase shape (`EmployeeID`/`salary_LPA`/...). The brief states the
    HRMS schema was migrated mid-year, so the new-shape record is the
    later, corrected export for that employee — not an independent
    conflicting source. This is documented identically in the README.
    """
    normalized = [_normalize_one(r) for r in raw_records if (r.get("EmployeeID") or r.get("employee_id"))]

    by_id: dict[str, list[dict]] = {}
    for rec in normalized:
        by_id.setdefault(rec["employee_id"], []).append(rec)

    resolved_conflicts = []
    final_records = []
    for employee_id, variants in by_id.items():
        if len(variants) == 1:
            final_records.append(variants[0])
            continue

        flat = [v for v in variants if v["schema_variant"] == "flat_snake"]
        kept = flat[-1] if flat else variants[-1]
        dropped = [v for v in variants if v is not kept]
        final_records.append(kept)
        resolved_conflicts.append(
            {
                "employee_id": employee_id,
                "kept_schema_variant": kept["schema_variant"],
                "kept_role": kept["role"],
                "dropped_variants": [d["schema_variant"] for d in dropped],
                "dropped_roles": [d["role"] for d in dropped],
                "reason": "duplicate employee_id; kept the newer flat-schema record "
                "per the documented mid-year HRMS migration",
            }
        )

    return pd.DataFrame.from_records(final_records), resolved_conflicts