from app.pipeline.join import NormalizedDataset


def build_quality_report(dataset: NormalizedDataset) -> dict:
    """Derives every quality-report number by reading the flag columns the
    pipeline already produced — this module computes nothing new, it only
    counts, so the numbers shown in the UI can never drift from the actual
    filtering logic used by the aggregations.
    """
    activity = dataset.activity
    total_rows = len(activity)

    duplicate_rows = int(activity["is_duplicate"].sum())
    unattributed_rows = int(activity["is_unattributed"].sum())
    timestamp_unparseable = int(activity["timestamp_unparseable"].sum())
    app_unmapped = int(activity["app_unmapped"].sum())
    task_unmapped = int(activity["task_unmapped"].sum())
    repetitive_unknown = int(activity["is_repetitive_unknown"].sum())

    duration_flag_counts = activity["duration_flag"].value_counts(dropna=True).to_dict()
    duration_flagged_total = int(activity["duration_flag"].notna().sum())

    usable_rows = activity[(~activity["is_duplicate"]) & (activity["employee_id"].notna())]

    return {
        "activity": {
            "total_rows_ingested": total_rows,
            "duplicate_rows_dropped": duplicate_rows,
            "unattributed_employee_rows": unattributed_rows,
            "timestamp_unparseable_rows": timestamp_unparseable,
            "app_unmapped_rows": app_unmapped,
            "task_unmapped_rows": task_unmapped,
            "is_repetitive_unknown_rows": repetitive_unknown,
            "duration_flagged": {
                "blank": int(duration_flag_counts.get("blank", 0)),
                "negative": int(duration_flag_counts.get("negative", 0)),
                "zero": int(duration_flag_counts.get("zero", 0)),
                "outlier": int(duration_flag_counts.get("outlier", 0)),
                "unparseable": int(duration_flag_counts.get("unparseable", 0)),
                "total": duration_flagged_total,
            },
            "rows_usable_for_employee_level_analysis": int(len(usable_rows)),
        },
        "employees": {
            "unique_employees_after_dedup": len(dataset.employees) - len(dataset.employees_missing_from_hrms),
            "total_employees_in_normalized_dataset": int(
                dataset.employees["employee_id"].nunique()
            ),
            "resolved_duplicate_conflicts": dataset.resolved_employee_conflicts,
            "employees_missing_from_hrms": dataset.employees_missing_from_hrms,
            "employees_with_no_activity": dataset.employees_with_no_activity,
        },
    }