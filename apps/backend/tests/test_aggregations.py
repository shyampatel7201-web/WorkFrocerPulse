import pytest

from app.aggregations.anomaly import compute_anomalies
from app.aggregations.automation_ranking import compute_automation_ranking
from app.aggregations.breakdown import compute_breakdown
from app.aggregations.employee_drilldown import compute_employee_profile
from app.aggregations.headline_numbers import compute_headline_numbers
from app.aggregations.wow_trend import compute_wow_trend
from app.pipeline import run_pipeline


@pytest.fixture(scope="module")
def dataset():
    return run_pipeline().dataset


def test_headline_numbers_are_positive_and_documented(dataset):
    result = compute_headline_numbers(dataset)
    assert result["hours_per_month"] > 0
    assert result["inr_per_month"] > 0
    assert "formula" in result["methodology"]
    assert "E013" in result["methodology"]["excluded_employees_no_compensation_record"]


def test_headline_numbers_department_filter_is_subset_of_total(dataset):
    total = compute_headline_numbers(dataset)
    finance_only = compute_headline_numbers(dataset, {"department": "Finance"})
    assert finance_only["hours_per_month"] <= total["hours_per_month"]
    assert finance_only["inr_per_month"] <= total["inr_per_month"]


def test_automation_ranking_scores_bounded_and_sorted(dataset):
    result = compute_automation_ranking(dataset)
    scores = [row["score"] for row in result["ranking"]]
    assert scores == sorted(scores, reverse=True)
    assert all(0 <= s <= 1 for s in scores)
    assert "Uncategorized" not in [row["task_category"] for row in result["ranking"]]


def test_automation_ranking_top_n_respected(dataset):
    result = compute_automation_ranking(dataset, top_n=3)
    assert len(result["ranking"]) == 3


def test_breakdown_by_department_covers_all_six_departments(dataset):
    result = compute_breakdown(dataset, "department")
    groups = {row["group"] for row in result["rows"]}
    assert groups == {"Operations", "Finance", "Sales", "Customer Support", "HR", "Marketing"}


def test_breakdown_invalid_dimension_raises(dataset):
    with pytest.raises(ValueError):
        compute_breakdown(dataset, "bogus")


def test_employee_profile_known_employee(dataset):
    profile = compute_employee_profile(dataset, "e002")  # lowercase input should still resolve
    assert profile is not None
    assert profile["employee_id"] == "E002"
    assert profile["department"] == "Operations"
    assert len(profile["top_tasks"]) <= 5


def test_employee_profile_no_hrms_record_flagged(dataset):
    profile = compute_employee_profile(dataset, "E013")
    assert profile is not None
    assert profile["has_hrms_record"] is False
    assert profile["total_minutes_logged"] > 0


def test_employee_profile_unknown_id_returns_none(dataset):
    assert compute_employee_profile(dataset, "E999") is None


def test_wow_trend_repetitive_share_in_unit_range(dataset):
    result = compute_wow_trend(dataset, "repetitiveShare")
    for point in result["series"]:
        assert 0 <= point["repetitive_share"] <= 1


def test_wow_trend_unknown_dimension_raises(dataset):
    with pytest.raises(ValueError):
        compute_wow_trend(dataset, "bogus")


def test_anomalies_include_the_duration_sentinel(dataset):
    anomalies = compute_anomalies(dataset)
    sentinel = next((a for a in anomalies if a["type"] == "duration_sentinel"), None)
    assert sentinel is not None
    assert sentinel["row_count"] == 3
    assert set(sentinel["employee_ids"]) == {"E012", "E013"}