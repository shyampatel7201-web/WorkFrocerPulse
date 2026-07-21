from app.aggregations._common import apply_filters, observed_period_days, valid_duration_rows, with_employee_comp
from app.aggregations.automation_ranking import compute_category_scores
from app.pipeline.join import NormalizedDataset

DAYS_PER_MONTH = 30.0


def compute_headline_numbers(dataset: NormalizedDataset, filters: dict | None = None) -> dict:
    """The two headline numbers, both derived from the *same* automation-
    priority score used in the ranking table (each category's `score`
    doubles as its automation-feasibility multiplier) rather than an
    arbitrary flat discount — so the big number on the dashboard is
    traceable to the same formula the ranking table shows its work for.
    """
    category_scores = compute_category_scores(dataset, filters)

    observed_days = observed_period_days(dataset)
    scale_to_month = DAYS_PER_MONTH / observed_days if observed_days else 1.0

    if category_scores.empty:
        return _empty_result(observed_days, scale_to_month, dataset)

    scores_by_category = category_scores.set_index("task_category")["score"]

    df = valid_duration_rows(dataset)
    df = apply_filters(df, filters)
    repetitive = df[df["is_repetitive"] == True]  # noqa: E712

    repetitive_minutes_by_cat = repetitive.groupby("task_category")["duration_minutes"].sum()
    recoverable_minutes_by_cat = repetitive_minutes_by_cat * repetitive_minutes_by_cat.index.map(
        lambda c: scores_by_category.get(c, 0.0)
    )
    recoverable_hours_month = round(recoverable_minutes_by_cat.sum() * scale_to_month / 60.0, 1)

    repetitive_with_comp = with_employee_comp(dataset, repetitive)
    repetitive_with_comp = repetitive_with_comp[repetitive_with_comp["inr_per_minute"].notna()].copy()
    repetitive_with_comp["feasibility"] = repetitive_with_comp["task_category"].map(
        lambda c: scores_by_category.get(c, 0.0)
    )
    repetitive_with_comp["recoverable_inr"] = (
        repetitive_with_comp["duration_minutes"]
        * repetitive_with_comp["feasibility"]
        * repetitive_with_comp["inr_per_minute"]
    )
    recoverable_inr_month = round(repetitive_with_comp["recoverable_inr"].sum() * scale_to_month)

    return {
        "hours_per_month": recoverable_hours_month,
        "inr_per_month": recoverable_inr_month,
        "methodology": _methodology(observed_days, scale_to_month, dataset),
    }


def _methodology(observed_days: int, scale_to_month: float, dataset: NormalizedDataset) -> dict:
    return {
        "observed_period_days": observed_days,
        "scale_factor_to_30_day_month": round(scale_to_month, 3),
        "formula": (
            "For every task category: (repetitive minutes logged in that category) x "
            "(that category's automation-feasibility score, 0-1, from the automation-priority "
            "ranking formula) = recoverable minutes for that category. Summed across all "
            "categories, then scaled from the observed logging window to a 30-day month. "
            "The rupee figure repeats this per employee, additionally multiplying by that "
            "employee's INR-per-minute rate (derived from their HRMS annual compensation and "
            "working hours), and only includes employees with a resolvable HRMS compensation "
            "record."
        ),
        "excluded_employees_no_compensation_record": dataset.employees_missing_from_hrms,
        "note": "The feasibility score is not a flat assumption — it is the same 0-1 score "
        "shown per category in the automation-priority ranking, so this headline number and "
        "that table can never disagree.",
    }


def _empty_result(observed_days: int, scale_to_month: float, dataset: NormalizedDataset) -> dict:
    return {
        "hours_per_month": 0.0,
        "inr_per_month": 0,
        "methodology": _methodology(observed_days, scale_to_month, dataset),
    }