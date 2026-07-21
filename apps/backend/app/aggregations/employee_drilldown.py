import pandas as pd

from app.aggregations._common import valid_duration_rows
from app.pipeline.join import NormalizedDataset


def compute_employee_profile(dataset: NormalizedDataset, employee_id: str) -> dict | None:
    employee_id = employee_id.strip().upper()
    emp_rows = dataset.employees[dataset.employees["employee_id"] == employee_id]
    if emp_rows.empty:
        return None
    emp = emp_rows.iloc[0]

    df = valid_duration_rows(dataset)
    own = df[df["employee_id"] == employee_id]

    total_minutes = float(own["duration_minutes"].sum())
    known_rep = own[own["is_repetitive"].notna()]
    repetitive_share = float(known_rep["is_repetitive"].mean()) if not known_rep.empty else None

    total_by_task = own.groupby("task_category")["duration_minutes"].sum()
    repetitive_by_task = (
        own[own["is_repetitive"] == True].groupby("task_category")["duration_minutes"].sum()  # noqa: E712
    )
    top_tasks = (
        pd.DataFrame({"minutes": total_by_task, "repetitive_minutes": repetitive_by_task})
        .fillna(0.0)
        .sort_values("minutes", ascending=False)
        .head(5)
        .reset_index()
        .rename(columns={"task_category": "task_category"})
    )

    role = emp.get("role")
    peer_ids = dataset.employees[
        (dataset.employees["role"] == role) & (dataset.employees["employee_id"] != employee_id)
    ]["employee_id"].tolist()
    peer_activity = df[df["employee_id"].isin(peer_ids)]

    peer_avg_total_minutes = None
    peer_avg_repetitive_share = None
    if not peer_activity.empty:
        per_peer_minutes = peer_activity.groupby("employee_id")["duration_minutes"].sum()
        peer_avg_total_minutes = float(per_peer_minutes.mean())

        peer_known_rep = peer_activity[peer_activity["is_repetitive"].notna()]
        if not peer_known_rep.empty:
            per_peer_share = peer_known_rep.groupby("employee_id")["is_repetitive"].mean()
            peer_avg_repetitive_share = float(per_peer_share.mean())

    return {
        "employee_id": employee_id,
        "name": emp.get("name"),
        "department": emp.get("department"),
        "role": role,
        "has_hrms_record": bool(emp.get("has_hrms_record", True)),
        "total_minutes_logged": round(total_minutes, 1),
        "repetitive_share": round(repetitive_share, 3) if repetitive_share is not None else None,
        "top_tasks": top_tasks.to_dict(orient="records"),
        "peer_comparison": {
            "role": role,
            "peer_count": len(peer_ids),
            "peer_avg_total_minutes": round(peer_avg_total_minutes, 1) if peer_avg_total_minutes is not None else None,
            "peer_avg_repetitive_share": round(peer_avg_repetitive_share, 3)
            if peer_avg_repetitive_share is not None
            else None,
        },
    }