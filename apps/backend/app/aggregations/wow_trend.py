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