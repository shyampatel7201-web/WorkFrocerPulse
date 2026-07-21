from fastapi import APIRouter, HTTPException

from app.aggregations.anomaly import compute_anomalies
from app.aggregations.automation_ranking import compute_automation_ranking
from app.aggregations.breakdown import compute_breakdown
from app.aggregations.employee_drilldown import compute_employee_profile
from app.aggregations.headline_numbers import compute_headline_numbers
from app.aggregations.wow_trend import compute_wow_trend
from app.models import AggregateRequest
from app.pipeline import run_pipeline

router = APIRouter()


@router.post("/api/aggregate")
def post_aggregate(body: AggregateRequest):
    dataset = run_pipeline().dataset
    filters = body.filters.as_dict()
    params = body.params

    if body.type == "headline":
        return compute_headline_numbers(dataset, filters)

    if body.type == "breakdown":
        by = params.get("by", "task")
        try:
            return compute_breakdown(dataset, by, filters)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    if body.type == "ranking":
        top_n = params.get("topN")
        return compute_automation_ranking(dataset, filters, top_n)

    if body.type == "employeeProfile":
        employee_id = params.get("employeeId") or filters.get("employee_id")
        if not employee_id:
            raise HTTPException(status_code=400, detail="params.employeeId is required")
        profile = compute_employee_profile(dataset, employee_id)
        if profile is None:
            raise HTTPException(status_code=404, detail=f"No employee found for id {employee_id!r}")
        return profile

    if body.type == "wowTrend":
        dimension = params.get("dimension", "repetitiveShare")
        try:
            return compute_wow_trend(dataset, dimension, filters)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    if body.type == "anomaly":
        return {"anomalies": compute_anomalies(dataset)}

    raise HTTPException(status_code=400, detail=f"Unknown aggregate type: {body.type!r}")