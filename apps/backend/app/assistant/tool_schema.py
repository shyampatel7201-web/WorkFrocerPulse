_FILTER_PROPERTIES = {
    "department": {"type": "string", "description": "Exact canonical department name, e.g. 'Finance'."},
    "task_category": {"type": "string", "description": "Exact canonical task category, e.g. 'Email Triage'."},
    "app_used": {"type": "string", "description": "Exact canonical app name, e.g. 'Gmail'."},
    "week": {"type": "integer", "description": "Week bucket 1-3 relative to the start of the logged period."},
}

TOOL_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_data_overview",
            "description": "Returns the logged date range, department/employee counts, and a data-quality "
            "summary (rows dropped/flagged, employees missing HRMS records, employees with no activity). "
            "Call this first when you need general grounding context before answering.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_headline_numbers",
            "description": "Returns the two headline numbers: recoverable hours/month and recoverable INR/month "
            "through automation, plus the full methodology text explaining how they were computed. Optionally "
            "scoped with filters.",
            "parameters": {"type": "object", "properties": {**_FILTER_PROPERTIES}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_breakdown",
            "description": "Returns total minutes/hours/INR, repetitive share, and distinct-employee count "
            "grouped by task category, app, or department.",
            "parameters": {
                "type": "object",
                "properties": {
                    "by": {"type": "string", "enum": ["task", "app", "department"]},
                    **_FILTER_PROPERTIES,
                },
                "required": ["by"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_automation_ranking",
            "description": "Returns task categories ranked by automation-priority score (combining volume, "
            "repetitiveness, employee concentration, and rupee impact), with every formula component broken "
            "out. Use this to answer 'what should we automate next' style questions.",
            "parameters": {
                "type": "object",
                "properties": {"top_n": {"type": "integer"}, **_FILTER_PROPERTIES},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_employee_profile",
            "description": "Returns one employee's total logged minutes, repetitive-task share, top 5 tasks, "
            "and how they compare to peers in the same role.",
            "parameters": {
                "type": "object",
                "properties": {"employee_id": {"type": "string", "description": "e.g. 'E002'."}},
                "required": ["employee_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_wow_trend",
            "description": "Returns a week-by-week series aggregated across the WHOLE company (or whatever "
            "department/task filter is applied) - either overall repetitive-task share or the top-5 task "
            "categories' minutes. This answers 'did our repetitive-task share go up this week' at the "
            "company/department level. It does NOT break results down per employee - for 'which employees' "
            "or 'who' went up/down week over week, use get_employee_wow_change instead.",
            "parameters": {
                "type": "object",
                "properties": {
                    "dimension": {"type": "string", "enum": ["repetitiveShare", "topTasks"]},
                    **_FILTER_PROPERTIES,
                },
                "required": ["dimension"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_employee_wow_change",
            "description": "Returns, per employee, their repetitive-task share in their first vs. last week "
            "with data, the change, and whether it increased - with a full weekly breakdown for each person. "
            "This is the correct tool for any 'who/which employees' repetitive-task share went up or down "
            "week over week' question. Do NOT use get_custom_aggregate for this - it can only rank employees "
            "by an overall total, it cannot compute a week-over-week change.",
            "parameters": {"type": "object", "properties": {**_FILTER_PROPERTIES}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_anomalies",
            "description": "Returns every flagged anomaly (e.g. impossible duration sentinels, employees whose "
            "repetitive-task share is a statistical outlier vs department peers) with its justification.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_custom_aggregate",
            "description": "General-purpose escape hatch for ad-hoc questions the other tools don't directly "
            "cover: group by any dimension, compute any metric, filter, sort, and limit. Use this rather than "
            "guessing a number when no other tool fits.",
            "parameters": {
                "type": "object",
                "properties": {
                    "group_by": {
                        "type": "string",
                        "enum": ["task_category", "app_used", "department", "employee_id", "week"],
                    },
                    "metric": {
                        "type": "string",
                        "enum": ["minutes", "hours", "inr", "row_count", "repetitive_share"],
                    },
                    "sort": {"type": "string", "enum": ["asc", "desc"]},
                    "limit": {"type": "integer"},
                    "employee_id": {"type": "string"},
                    **_FILTER_PROPERTIES,
                },
                "required": ["group_by", "metric"],
            },
        },
    },
]