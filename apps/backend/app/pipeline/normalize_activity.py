from datetime import datetime

import pandas as pd

from app.config import DURATION_MAX_MINUTES, DURATION_MIN_MINUTES
from app.pipeline.canonical_maps import canonicalize_app, canonicalize_boolean, canonicalize_task

# Tried in order; the CSV is confirmed (by enumerating every raw timestamp
# value) to contain exactly these four shapes — slash-style, ISO with a
# literal "T", and space-separated with or without seconds.
_TIMESTAMP_FORMATS = [
    "%d/%m/%Y %H:%M",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
]


def _parse_timestamp(raw: str) -> datetime | None:
    raw = raw.strip()
    for fmt in _TIMESTAMP_FORMATS:
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    return None


def _parse_duration(raw: str) -> tuple[float | None, bool, str | None]:
    """Returns (value_or_None, is_valid, flag_reason)."""
    raw = raw.strip()
    if raw == "":
        return None, False, "blank"
    try:
        value = float(raw)
    except ValueError:
        return None, False, "unparseable"
    if value < DURATION_MIN_MINUTES:
        return value, False, "negative"
    if value == 0:
        return value, False, "zero"
    if value > DURATION_MAX_MINUTES:
        return value, False, "outlier"
    return value, True, None


def normalize_activity_rows(raw_rows: list[dict]) -> pd.DataFrame:
    """Row-by-row normalization. Every row survives this step (nothing is
    dropped here) — invalid/unparseable values are flagged, not deleted, so
    the resulting DataFrame is itself the audit trail. Deduplication and
    employee-join concerns are handled by the caller (join.py), which
    filters on the flag columns produced here.
    """
    records = []
    for row_id, row in enumerate(raw_rows):
        employee_id_raw = row["employee_id"].strip()
        is_unattributed = employee_id_raw == "?"
        employee_id = None if (is_unattributed or employee_id_raw == "") else employee_id_raw.upper()

        department = row["department"].strip()

        parsed_ts = _parse_timestamp(row["timestamp"])

        app_used, app_unmapped = canonicalize_app(row["app_used"])
        task_category, task_unmapped = canonicalize_task(row["task_category"])

        duration_value, duration_valid, duration_flag = _parse_duration(row["duration_minutes"])

        is_repetitive = canonicalize_boolean(row["is_repetitive"])

        records.append(
            {
                "row_id": row_id,
                "employee_id_raw": employee_id_raw,
                "employee_id": employee_id,
                "is_unattributed": is_unattributed,
                "department": department,
                "timestamp_raw": row["timestamp"],
                "timestamp": parsed_ts,
                "date": parsed_ts.date() if parsed_ts else None,
                "timestamp_unparseable": parsed_ts is None,
                "app_used_raw": row["app_used"],
                "app_used": app_used,
                "app_unmapped": app_unmapped,
                "task_category_raw": row["task_category"],
                "task_category": task_category,
                "task_unmapped": task_unmapped,
                "duration_minutes_raw": row["duration_minutes"],
                "duration_minutes": duration_value,
                "duration_valid": duration_valid,
                "duration_flag": duration_flag,
                "is_repetitive_raw": row["is_repetitive"],
                "is_repetitive": is_repetitive,
                "is_repetitive_unknown": is_repetitive is None,
            }
        )

    df = pd.DataFrame.from_records(records)

    # Exact-duplicate detection: same raw values across every source
    # column. Two such pairs are confirmed present in the source file.
    # Keep the first occurrence as canonical; flag the rest.
    dup_key_cols = [
        "employee_id_raw",
        "department",
        "timestamp_raw",
        "app_used_raw",
        "task_category_raw",
        "duration_minutes_raw",
        "is_repetitive_raw",
    ]
    df["is_duplicate"] = df.duplicated(subset=dup_key_cols, keep="first")

    # Assign each row to a week bucket (1-4) relative to the earliest
    # parseable date in the dataset, for week-over-week trend analysis.
    valid_dates = df.loc[df["date"].notna(), "date"]
    if not valid_dates.empty:
        min_date = valid_dates.min()
        df["week"] = df["date"].apply(
            lambda d: min(((d - min_date).days // 7) + 1, 4) if pd.notna(d) else None
        )
    else:
        df["week"] = None

    return df