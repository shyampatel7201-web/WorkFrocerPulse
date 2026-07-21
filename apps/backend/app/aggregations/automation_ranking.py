import pandas as pd

from app.aggregations._common import apply_filters, normalize_series, valid_duration_rows, with_employee_comp
from app.pipeline.canonical_maps import UNCATEGORIZED_TASK
from app.pipeline.join import NormalizedDataset

# Weights are deliberately front-loaded toward what the COO explicitly
# asked for (repetitiveness + rupee impact), with volume acting as a floor
# (a highly repetitive but tiny-volume task isn't worth automating first)
# and employee-concentration as a secondary tiebreaker (a task many people
# do is easier to standardize and roll out automation for).
WEIGHT_REPETITIVENESS = 0.30
WEIGHT_RUPEE_IMPACT = 0.30
WEIGHT_VOLUME = 0.25
WEIGHT_CONCENTRATION = 0.15


def compute_category_scores(dataset: NormalizedDataset, filters: dict | None = None) -> pd.DataFrame:
    """Returns one row per task category with every formula component and
    the final 0-1 automation-priority `score`. This DataFrame is the single
    source of truth for both the ranking table and the headline recoverable
    hours/₹ numbers (which use `score` as each category's automation-
    feasibility multiplier) — so the two can never disagree.
    """
    df = valid_duration_rows(dataset)
    df = apply_filters(df, filters)
    df = df[df["task_category"] != UNCATEGORIZED_TASK]

    if df.empty:
        return pd.DataFrame(
            columns=[
                "task_category",
                "volume_minutes",
                "row_count",
                "distinct_employees",
                "repetitiveness",
                "rupee_impact",
                "concentration",
                "volume_norm",
                "rupee_norm",
                "concentration_norm",
                "score",
            ]
        )

    total_employees = max(df["employee_id"].nunique(), 1)

    grouped = df.groupby("task_category").agg(
        volume_minutes=("duration_minutes", "sum"),
        row_count=("duration_minutes", "count"),
        distinct_employees=("employee_id", "nunique"),
    )

    known_rep = df[df["is_repetitive"].notna()]
    rep_rate = known_rep.groupby("task_category")["is_repetitive"].mean()
    grouped["repetitiveness"] = rep_rate.reindex(grouped.index).fillna(0.0)

    df_with_comp = with_employee_comp(dataset, df)
    costed = df_with_comp[df_with_comp["inr_per_minute"].notna()].copy()
    costed["cost_inr"] = costed["duration_minutes"] * costed["inr_per_minute"]
    rupee_impact = costed.groupby("task_category")["cost_inr"].sum()
    grouped["rupee_impact"] = rupee_impact.reindex(grouped.index).fillna(0.0)

    grouped["concentration"] = grouped["distinct_employees"] / total_employees

    grouped["volume_norm"] = normalize_series(grouped["volume_minutes"])
    grouped["rupee_norm"] = normalize_series(grouped["rupee_impact"])
    grouped["concentration_norm"] = normalize_series(grouped["concentration"])

    grouped["score"] = (
        WEIGHT_REPETITIVENESS * grouped["repetitiveness"]
        + WEIGHT_RUPEE_IMPACT * grouped["rupee_norm"]
        + WEIGHT_VOLUME * grouped["volume_norm"]
        + WEIGHT_CONCENTRATION * grouped["concentration_norm"]
    )

    return grouped.reset_index().sort_values("score", ascending=False).reset_index(drop=True)


def compute_automation_ranking(dataset: NormalizedDataset, filters: dict | None = None, top_n: int | None = None) -> dict:
    scores = compute_category_scores(dataset, filters)
    # top_n is not guaranteed to actually be an int at this point - callers
    # include the AI tool layer, where an LLM can emit "1" instead of 1 in
    # tool-call JSON despite the schema saying integer. Coerced here, at the
    # one place both the REST router and the AI tool funnel through, rather
    # than trusting every caller to have already validated it.
    if top_n is not None and not isinstance(top_n, bool):
        try:
            top_n = int(top_n)
        except (TypeError, ValueError):
            top_n = None
    if top_n:
        scores = scores.head(top_n)

    rows = scores.round(
        {
            "repetitiveness": 3,
            "rupee_impact": 0,
            "concentration": 3,
            "volume_norm": 3,
            "rupee_norm": 3,
            "concentration_norm": 3,
            "score": 3,
        }
    ).to_dict(orient="records")

    return {
        "ranking": rows,
        "methodology": {
            "formula": "score = 0.30 x repetitiveness + 0.30 x rupee_impact(normalized) "
            "+ 0.25 x volume(normalized) + 0.15 x employee_concentration(normalized)",
            "weights": {
                "repetitiveness": WEIGHT_REPETITIVENESS,
                "rupee_impact": WEIGHT_RUPEE_IMPACT,
                "volume": WEIGHT_VOLUME,
                "employee_concentration": WEIGHT_CONCENTRATION,
            },
            "rationale": "Repetitiveness and rupee impact are weighted highest because they are "
            "literally what the COO asked about (time and money). Volume acts as a floor so a "
            "rare-but-100%-repetitive task doesn't outrank a high-volume one. Employee "
            "concentration is weighted lowest but still counted, since a task performed by many "
            "people is easier to standardize and roll an automation out to.",
        },
    }