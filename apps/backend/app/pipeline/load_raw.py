import csv
import json

from app.config import ACTIVITY_CSV_PATH, EMPLOYEES_JSON_PATH


def load_raw_activity() -> list[dict]:
    """Read the activity log CSV with zero interpretation — every value
    stays a raw string exactly as it appears on disk. Normalization is a
    separate, testable step (see normalize_activity.py)."""
    with open(ACTIVITY_CSV_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [dict(row) for row in reader]


def load_raw_employees() -> list[dict]:
    """Read the HRMS export and return the raw per-employee record list
    (data.employees), shapes untouched."""
    with open(EMPLOYEES_JSON_PATH, encoding="utf-8") as f:
        payload = json.load(f)
    return payload["employees"]