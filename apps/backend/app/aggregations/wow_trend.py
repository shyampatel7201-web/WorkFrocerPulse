from app.aggregations._common import apply_filters, valid_duration_rows
from app.pipeline.join import NormalizedDataset


def compute_wow_trend(dataset: NormalizedDataset, dimension: str = "repetitiveShare", filters: dict | None = None) -> dict:
    df = valid_duration_rows(dataset)
    df = apply_filters(df, filters)
    df = df[df["week"].notna()]

    if dimension == "repetitiveShare":
        known = df[df["is_repetitive"].notna()]
        series = known.groupby("week")["is_repetitive"].mean().reset_index()
        series = series.rename(columns={"is_repetitive": "repetitive_share"})
        series["repetitive_share"] = series["repetitive_share"].round(3)
        series["week"] = series["week"].astype(int)
        return {"dimension": dimension, "series": series.to_dict(orient="records")}

    if dimension == "topTasks":
        top5 = (
            df.groupby("task_category")["duration_minutes"].sum().sort_values(ascending=False).head(5).index.tolist()
        )
        subset = df[df["task_category"].isin(top5)]
        pivot = subset.groupby(["week", "task_category"])["duration_minutes"].sum().reset_index()
        pivot["week"] = pivot["week"].astype(int)
        return {"dimension": dimension, "top_categories": top5, "series": pivot.to_dict(orient="records")}

    raise ValueError(f"Unknown wow_trend dimension: {dimension!r}")


def compute_employee_wow_change(dataset: NormalizedDataset, filters: dict | None = None) -> dict:
    """Per-employee week-over-week repetitive-task-share change: compares
    each employee's first vs. last week with known repetitive-task data.

    This is a distinct computation from compute_wow_trend's "repetitiveShare"
    dimension, which only aggregates *across all* employees per week — it
    cannot answer "whose share went up," only "did the company's share go
    up." Built specifically because that per-employee question is one of
    the brief's three named example prompts for the AI assistant, and no
    existing tool could ground an answer to it (an early live test showed
    the assistant substituting an overall repetitive-share ranking instead,
    which is grounded in real numbers but answers a different question).
    """
    df = valid_duration_rows(dataset)
    df = apply_filters(df, filters)
    df = df[df["week"].notna() & df["is_repetitive"].notna() & df["employee_id"].notna()]

    if df.empty:
        return {"employees": []}

    weekly = df.groupby(["employee_id", "week"])["is_repetitive"].mean().reset_index(name="repetitive_share")
    weekly["week"] = weekly["week"].astype(int)

    results = []
    for employee_id, group in weekly.groupby("employee_id"):
        group = group.sort_values("week")
        if len(group) < 2:
            continue
        first_week = group.iloc[0]
        last_week = group.iloc[-1]
        delta = round(float(last_week["repetitive_share"] - first_week["repetitive_share"]), 3)
        results.append(
            {
                "employee_id": employee_id,
                "first_week": int(first_week["week"]),
                "first_week_share": round(float(first_week["repetitive_share"]), 3),
                "last_week": int(last_week["week"]),
                "last_week_share": round(float(last_week["repetitive_share"]), 3),
                "change": delta,
                "increased": delta > 0,
                "weekly_breakdown": group[["week", "repetitive_share"]].round(3).to_dict(orient="records"),
            }
        )

    results.sort(key=lambda r: r["change"], reverse=True)
    return {"employees": results}