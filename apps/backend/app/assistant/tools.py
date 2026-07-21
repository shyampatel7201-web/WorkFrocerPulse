from app.aggregations._common import apply_filters, valid_duration_rows, with_employee_comp
from app.aggregations.anomaly import compute_anomalies
from app.aggregations.automation_ranking import compute_automation_ranking
from app.aggregations.breakdown import compute_breakdown
from app.aggregations.employee_drilldown import compute_employee_profile
from app.aggregations.headline_numbers import compute_headline_numbers
from app.aggregations.wow_trend import compute_employee_wow_change, compute_wow_trend
from app.pipeline import run_pipeline

_CUSTOM_GROUP_COLUMNS = {"task_category", "app_used", "department", "employee_id", "week"}
_CUSTOM_METRICS = {"minutes", "hours", "inr", "row_count", "repetitive_share"}


def _coerce_int(value) -> int | None:
    """LLM tool-call arguments are not guaranteed to respect the JSON schema
    type even when it says "integer" - models frequently emit numbers as
    strings (e.g. top_n: "1"). Every numeric arg from the model is coerced
    defensively here rather than trusted, since a raw string reaching
    pandas (e.g. `.head("1")`) raises rather than silently misbehaving.
    """
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _filters_from_args(args: dict) -> dict:
    return {
        "department": args.get("department"),
        "task_category": args.get("task_category"),
        "app_used": args.get("app_used"),
        "employee_id": args.get("employee_id"),
        "week": _coerce_int(args.get("week")),
    }


def tool_get_data_overview(args: dict) -> dict:
    result = run_pipeline()
    ds = result.dataset
    activity = ds.activity
    dates = activity.loc[activity["date"].notna(), "date"]
    return {
        "date_range": {
            "start": str(dates.min()) if not dates.empty else None,
            "end": str(dates.max()) if not dates.empty else None,
        },
        "departments": sorted(ds.employees["department"].dropna().unique().tolist()),
        "employee_count": int(ds.employees["employee_id"].nunique()),
        "activity_row_count_ingested": int(len(activity)),
        "activity_row_count_usable": int(len(valid_duration_rows(ds))),
        "quality_report_summary": {
            "duplicate_rows_dropped": result.quality_report["activity"]["duplicate_rows_dropped"],
            "duration_flagged_total": result.quality_report["activity"]["duration_flagged"]["total"],
            "employees_missing_from_hrms": result.quality_report["employees"]["employees_missing_from_hrms"],
            "employees_with_no_activity": result.quality_report["employees"]["employees_with_no_activity"],
        },
    }


def tool_get_headline_numbers(args: dict) -> dict:
    dataset = run_pipeline().dataset
    return compute_headline_numbers(dataset, _filters_from_args(args))


def tool_get_breakdown(args: dict) -> dict:
    dataset = run_pipeline().dataset
    return compute_breakdown(dataset, args.get("by", "task"), _filters_from_args(args))


def tool_get_automation_ranking(args: dict) -> dict:
    dataset = run_pipeline().dataset
    return compute_automation_ranking(dataset, _filters_from_args(args), _coerce_int(args.get("top_n")))


def tool_get_employee_profile(args: dict) -> dict:
    dataset = run_pipeline().dataset
    employee_id = args.get("employee_id")
    if not employee_id:
        return {"error": "employee_id is required"}
    profile = compute_employee_profile(dataset, employee_id)
    if profile is None:
        return {"error": f"No employee found for id {employee_id!r}"}
    return profile


def tool_get_wow_trend(args: dict) -> dict:
    dataset = run_pipeline().dataset
    return compute_wow_trend(dataset, args.get("dimension", "repetitiveShare"), _filters_from_args(args))


def tool_get_employee_wow_change(args: dict) -> dict:
    dataset = run_pipeline().dataset
    return compute_employee_wow_change(dataset, _filters_from_args(args))


def tool_get_anomalies(args: dict) -> dict:
    dataset = run_pipeline().dataset
    return {"anomalies": compute_anomalies(dataset)}


def tool_get_custom_aggregate(args: dict) -> dict:
    dataset = run_pipeline().dataset
    group_by = args.get("group_by")
    metric = args.get("metric", "minutes")
    if group_by not in _CUSTOM_GROUP_COLUMNS:
        return {"error": f"group_by must be one of {sorted(_CUSTOM_GROUP_COLUMNS)}"}
    if metric not in _CUSTOM_METRICS:
        return {"error": f"metric must be one of {sorted(_CUSTOM_METRICS)}"}

    df = valid_duration_rows(dataset)
    df = apply_filters(df, _filters_from_args(args))
    if df.empty:
        return {"rows": []}

    if metric == "row_count":
        series = df.groupby(group_by).size()
    elif metric == "minutes":
        series = df.groupby(group_by)["duration_minutes"].sum()
    elif metric == "hours":
        series = df.groupby(group_by)["duration_minutes"].sum() / 60.0
    elif metric == "repetitive_share":
        known = df[df["is_repetitive"].notna()]
        series = known.groupby(group_by)["is_repetitive"].mean()
    else:  # inr
        with_comp = with_employee_comp(dataset, df)
        costed = with_comp[with_comp["inr_per_minute"].notna()].copy()
        costed["cost_inr"] = costed["duration_minutes"] * costed["inr_per_minute"]
        series = costed.groupby(group_by)["cost_inr"].sum()

    ascending = args.get("sort", "desc") == "asc"
    series = series.sort_values(ascending=ascending)
    limit = _coerce_int(args.get("limit"))
    if limit:
        series = series.head(limit)

    return {
        "group_by": group_by,
        "metric": metric,
        "rows": [{"group": str(k), "value": round(float(v), 3)} for k, v in series.items()],
    }


TOOL_IMPLEMENTATIONS = {
    "get_data_overview": tool_get_data_overview,
    "get_headline_numbers": tool_get_headline_numbers,
    "get_breakdown": tool_get_breakdown,
    "get_automation_ranking": tool_get_automation_ranking,
    "get_employee_profile": tool_get_employee_profile,
    "get_wow_trend": tool_get_wow_trend,
    "get_employee_wow_change": tool_get_employee_wow_change,
    "get_anomalies": tool_get_anomalies,
    "get_custom_aggregate": tool_get_custom_aggregate,
}