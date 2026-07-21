import pandas as pd

from app.aggregations._common import apply_filters, valid_duration_rows, with_employee_comp
from app.pipeline.join import NormalizedDataset

_GROUP_COLUMNS = {"task": "task_category", "app": "app_used", "department": "department"}


def compute_breakdown(dataset: NormalizedDataset, by: str, filters: dict | None = None) -> dict:
    if by not in _GROUP_COLUMNS:
        raise ValueError(f"by must be one of {sorted(_GROUP_COLUMNS)}, got {by!r}")
    col = _GROUP_COLUMNS[by]

    df = valid_duration_rows(dataset)
    df = apply_filters(df, filters)

    if df.empty:
        return {"by": by, "rows": []}

    grouped = df.groupby(col).agg(
        total_minutes=("duration_minutes", "sum"),
        row_count=("duration_minutes", "count"),
        distinct_employees=("employee_id", "nunique"),
    )

    repetitive_minutes = df[df["is_repetitive"] == True].groupby(col)["duration_minutes"].sum()  # noqa: E712
    grouped["repetitive_minutes"] = repetitive_minutes.reindex(grouped.index).fillna(0.0)
    grouped["repetitive_share"] = (grouped["repetitive_minutes"] / grouped["total_minutes"]).round(3)

    df_with_comp = with_employee_comp(dataset, df)
    costed = df_with_comp[df_with_comp["inr_per_minute"].notna()].copy()
    costed["cost_inr"] = costed["duration_minutes"] * costed["inr_per_minute"]
    total_inr = costed.groupby(col)["cost_inr"].sum()
    grouped["total_inr"] = total_inr.reindex(grouped.index).fillna(0.0).round(0)

    grouped["total_hours"] = (grouped["total_minutes"] / 60.0).round(1)

    grouped = grouped.sort_values("total_minutes", ascending=False).reset_index()
    grouped = grouped.rename(columns={col: "group"})

    return {"by": by, "rows": grouped.to_dict(orient="records")}