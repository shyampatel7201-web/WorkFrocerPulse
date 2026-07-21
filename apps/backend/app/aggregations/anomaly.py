from app.aggregations._common import valid_duration_rows
from app.pipeline.join import NormalizedDataset

Z_SCORE_THRESHOLD = 2.0
MAX_EMPLOYEE_ANOMALIES = 3


def compute_anomalies(dataset: NormalizedDataset) -> list[dict]:
    anomalies = []

    sentinel = _duration_sentinel_anomaly(dataset)
    if sentinel:
        anomalies.append(sentinel)

    anomalies.extend(_employee_repetitive_share_outliers(dataset))

    return anomalies


def _duration_sentinel_anomaly(dataset: NormalizedDataset) -> dict | None:
    outliers = dataset.activity[dataset.activity["duration_flag"] == "outlier"]
    if outliers.empty:
        return None

    distinct_values = sorted(outliers["duration_minutes"].dropna().unique().tolist())
    employees = sorted(outliers["employee_id"].dropna().unique().tolist())
    departments = sorted(outliers["department"].dropna().unique().tolist())

    return {
        "type": "duration_sentinel",
        "title": f"{len(outliers)} rows logged a {int(distinct_values[0])}-minute single-task duration",
        "row_count": int(len(outliers)),
        "employee_ids": employees,
        "departments": departments,
        "justification": (
            f"duration_minutes = {int(distinct_values[0])} appears identically on "
            f"{len(outliers)} separate rows, all in {', '.join(departments)}, concentrated on "
            f"{len(employees)} employee(s) ({', '.join(employees)}). A real single logged task "
            "taking over 16 hours is implausible — this is far more consistent with a "
            "data-entry or export sentinel/error value than a genuine duration. These rows are "
            "excluded from every time and rupee sum on the dashboard; surfaced here because the "
            "concentration in one department may point to a logging-tool issue specific to that "
            "team, worth a follow-up independent of the automation analysis."
        ),
    }


def _employee_repetitive_share_outliers(dataset: NormalizedDataset) -> list[dict]:
    df = valid_duration_rows(dataset)
    known = df[df["is_repetitive"].notna() & df["week"].notna()]
    if known.empty:
        return []

    weekly = known.groupby(["employee_id", "week"])["is_repetitive"].mean().reset_index(name="repetitive_share")
    emp_department = dataset.employees.set_index("employee_id")["department"]
    weekly["department"] = weekly["employee_id"].map(emp_department)
    weekly = weekly.dropna(subset=["department"])
    if weekly.empty:
        return []

    dept_stats = weekly.groupby("department")["repetitive_share"].agg(["mean", "std"])

    def z_score(row) -> float:
        stats = dept_stats.loc[row["department"]]
        std = stats["std"]
        if std is None or std != std or std == 0:  # NaN-safe check without importing pandas here
            return 0.0
        return (row["repetitive_share"] - stats["mean"]) / std

    weekly["z_score"] = weekly.apply(z_score, axis=1)
    flagged = weekly[weekly["z_score"].abs() > Z_SCORE_THRESHOLD].copy()
    flagged["abs_z"] = flagged["z_score"].abs()
    flagged = flagged.sort_values("abs_z", ascending=False).head(MAX_EMPLOYEE_ANOMALIES)

    results = []
    for _, row in flagged.iterrows():
        dept_mean = dept_stats.loc[row["department"], "mean"]
        results.append(
            {
                "type": "employee_repetitive_share_outlier",
                "title": (
                    f"{row['employee_id']} ({row['department']}) week {int(row['week'])} "
                    f"repetitive-task share is {row['z_score']:.1f} std dev from department peers"
                ),
                "employee_ids": [row["employee_id"]],
                "week": int(row["week"]),
                "repetitive_share": round(float(row["repetitive_share"]), 3),
                "department_mean_repetitive_share": round(float(dept_mean), 3),
                "z_score": round(float(row["z_score"]), 2),
                "justification": (
                    "Flagged because this employee's weekly repetitive-task share deviates more "
                    "than 2 standard deviations from their department peers' average that same "
                    "week — worth a manual check before treating it as either a genuine "
                    "automation opportunity or a logging inconsistency."
                ),
            }
        )
    return results