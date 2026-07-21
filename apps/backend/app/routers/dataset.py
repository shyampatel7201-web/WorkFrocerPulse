from fastapi import APIRouter

from app.pipeline import run_pipeline
from app.utils import dataframe_to_records

router = APIRouter()

_ACTIVITY_COLUMNS = [
    "row_id",
    "employee_id",
    "employee_id_raw",
    "is_unattributed",
    "department",
    "timestamp",
    "date",
    "week",
    "app_used",
    "app_used_raw",
    "app_unmapped",
    "task_category",
    "task_category_raw",
    "task_unmapped",
    "duration_minutes",
    "duration_minutes_raw",
    "duration_valid",
    "duration_flag",
    "is_repetitive",
    "is_repetitive_raw",
    "is_duplicate",
]

_EMPLOYEE_COLUMNS = [
    "employee_id",
    "name",
    "department",
    "role",
    "tenure_months",
    "working_hours_start",
    "working_hours_end",
    "hours_per_day",
    "hours_per_day_source",
    "comp_annual_inr",
    "comp_source",
    "monthly_inr",
    "inr_per_minute",
    "status",
    "terminated_on",
    "schema_variant",
    "has_hrms_record",
    "has_activity",
]


@router.get("/api/dataset")
def get_dataset():
    result = run_pipeline()
    return {
        "activity": dataframe_to_records(result.dataset.activity, _ACTIVITY_COLUMNS),
        "employees": dataframe_to_records(result.dataset.employees, _EMPLOYEE_COLUMNS),
        "quality_report": result.quality_report,
    }