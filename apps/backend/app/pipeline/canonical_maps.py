"""Synonym -> canonical lookup tables for `app_used` and `task_category`.

Built directly from the full inventory of raw values actually present in
`data/activity_logs.csv` (51 distinct `app_used` spellings, 64 distinct
`task_category` spellings — verified by enumerating every unique value in
the source file, not guessed from a sample). Keys are lowercased and
whitespace-trimmed before lookup, so casing/padding variants collapse
automatically; only genuinely different spellings/abbreviations need an
explicit entry below.
"""

UNKNOWN_APP = "Unknown"
UNCATEGORIZED_TASK = "Uncategorized"

_APP_SENTINELS = {"", "-", "na"}

APP_CANONICAL_MAP: dict[str, str] = {
    "gmail": "Gmail",
    "chrome": "Chrome",
    "google chrome": "Chrome",
    "excel": "Excel",
    "ms excel": "Excel",
    "microsoft excel": "Excel",
    "jira": "Jira",
    "ms outlook": "Outlook",
    "outlook": "Outlook",
    "ms powerpoint": "PowerPoint",
    "powerpoint": "PowerPoint",
    "ppt": "PowerPoint",
    "ms word": "Word",
    "microsoft word": "Word",
    "word": "Word",
    "notion": "Notion",
    "sap": "SAP",
    "sfdc": "Salesforce",
    "sales force": "Salesforce",
    "salesforce": "Salesforce",
    "slack": "Slack",
    "tally erp": "Tally ERP",
    "tally": "Tally ERP",
    "whatsapp web": "WhatsApp",
    "whatsapp": "WhatsApp",
    "zoom": "Zoom",
    "zoho crm": "Zoho CRM",
    "zoho": "Zoho CRM",
}

_TASK_SENTINELS = {"", "-", "na"}

TASK_CANONICAL_MAP: dict[str, str] = {
    "bookkeeping": "Bookkeeping",
    "crm update": "CRM Updates",
    "crm updates": "CRM Updates",
    "cal mgmt": "Calendar Management",
    "calendar mgmt": "Calendar Management",
    "calendar management": "Calendar Management",
    "client call": "Client Comms",
    "client comms": "Client Comms",
    "client communication": "Client Comms",
    "data entry": "Data Entry",
    "data-entry": "Data Entry",
    "deck building": "Deck Building",
    "slide building": "Deck Building",
    "docs": "Documentation",
    "documentation": "Documentation",
    "document drafting": "Document Drafting",
    "drafting": "Document Drafting",
    "doc drafting": "Document Drafting",
    "email triage": "Email Triage",
    "gst filing prep": "GST Filing",
    "gst prep": "GST Filing",
    "internal comms": "Internal Comms",
    "internal communication": "Internal Comms",
    "internal meeting": "Meetings",
    "meetings": "Meetings",
    "invoice proc": "Invoice Processing",
    "invoice processing": "Invoice Processing",
    "lead entry": "Lead Entry",
    "lead-entry": "Lead Entry",
    "notes": "Notes",
    "pipeline review": "Pipeline Review",
    "reporting": "Reporting",
    "recon": "Reconciliation",
    "reconciliation": "Reconciliation",
    "research": "Research",
    "status updates": "Status Updates",
    "ticket updates": "Ticket Updates",
    "vendor mgmt": "Vendor Management",
    "vendor management": "Vendor Management",
    "vendor portals": "Vendor Portals",
}


def canonicalize_app(raw: str) -> tuple[str, bool]:
    """Returns (canonical_name, was_unmapped_flag)."""
    key = raw.strip().lower()
    if key in _APP_SENTINELS:
        return UNKNOWN_APP, True
    canonical = APP_CANONICAL_MAP.get(key)
    if canonical is None:
        return raw.strip() or UNKNOWN_APP, True
    return canonical, False


def canonicalize_task(raw: str) -> tuple[str, bool]:
    """Returns (canonical_name, was_unmapped_flag)."""
    key = raw.strip().lower()
    if key in _TASK_SENTINELS:
        return UNCATEGORIZED_TASK, True
    canonical = TASK_CANONICAL_MAP.get(key)
    if canonical is None:
        return raw.strip() or UNCATEGORIZED_TASK, True
    return canonical, False


TRUE_SPELLINGS = {"true", "yes", "1"}
FALSE_SPELLINGS = {"false", "no", "0"}


def canonicalize_boolean(raw: str) -> bool | None:
    """Maps the 11 observed spellings of is_repetitive to True/False/None.

    None means "unknown" (raw value was e.g. "-" or blank) — callers must
    exclude these rows from repetitive-share calculations rather than
    defaulting them to False, since that would silently understate the
    repetitive-task share.
    """
    key = raw.strip().lower()
    if key in TRUE_SPELLINGS:
        return True
    if key in FALSE_SPELLINGS:
        return False
    return None