"""Pytest suite pinned to the exact planted data-quality issues in
activity_logs.csv and employees.json, verified by direct inspection of the
raw files before this pipeline was written. These numbers must not drift —
if a future change to the normalization logic breaks one of these counts,
that's a regression in the highest-weighted (Data Sense) part of the brief.
"""

import pytest

from app.pipeline import run_pipeline
from app.pipeline.canonical_maps import canonicalize_app, canonicalize_boolean, canonicalize_task
from app.pipeline.normalize_activity import _parse_timestamp


@pytest.fixture(scope="module")
def pipeline_result():
    return run_pipeline()


@pytest.fixture(scope="module")
def dataset(pipeline_result):
    return pipeline_result.dataset


@pytest.fixture(scope="module")
def quality_report(pipeline_result):
    return pipeline_result.quality_report


# --- Activity row counts -----------------------------------------------------


def test_total_rows_ingested(quality_report):
    assert quality_report["activity"]["total_rows_ingested"] == 539


def test_exact_duplicate_rows_flagged(quality_report):
    # Two exact-duplicate row pairs are present in the source CSV (both for E010).
    assert quality_report["activity"]["duplicate_rows_dropped"] == 2


def test_unattributed_employee_rows(quality_report):
    # Two rows have employee_id == "?" in the source CSV.
    assert quality_report["activity"]["unattributed_employee_rows"] == 2


def test_duration_flags(quality_report):
    flags = quality_report["activity"]["duration_flagged"]
    assert flags["blank"] == 3
    assert flags["negative"] == 1
    assert flags["zero"] == 0
    assert flags["outlier"] == 3  # the three planted 999-minute sentinel rows
    assert flags["total"] == 7


def test_is_repetitive_unknown_rows(quality_report):
    # Two rows use "-" for is_repetitive, the 11th spelling that is neither
    # true-ish nor false-ish.
    assert quality_report["activity"]["is_repetitive_unknown_rows"] == 2


def test_app_and_task_unmapped_counts(quality_report):
    # app_used: 2 blank rows + "-" + "NA" = 4 sentinel/unmapped rows.
    assert quality_report["activity"]["app_unmapped_rows"] == 4
    # task_category: "-" + "NA" = 2 sentinel/unmapped rows.
    assert quality_report["activity"]["task_unmapped_rows"] == 2


def test_no_unparseable_timestamps(quality_report):
    assert quality_report["activity"]["timestamp_unparseable_rows"] == 0


# --- HRMS join issues: E007 duplicate, E013 missing, E099 extra -------------


def test_e007_duplicate_resolved_to_new_schema_record(dataset):
    e007_rows = dataset.employees[dataset.employees["employee_id"] == "E007"]
    assert len(e007_rows) == 1
    row = e007_rows.iloc[0]
    assert row["role"] == "Senior Account Executive"
    assert row["comp_annual_inr"] == 2_400_000
    assert row["schema_variant"] == "flat_snake"


def test_e007_conflict_is_documented_in_quality_report(quality_report):
    conflicts = quality_report["employees"]["resolved_duplicate_conflicts"]
    assert len(conflicts) == 1
    assert conflicts[0]["employee_id"] == "E007"
    assert "Account Executive" in conflicts[0]["dropped_roles"]


def test_e013_missing_from_hrms_is_flagged_not_dropped(dataset, quality_report):
    assert "E013" in quality_report["employees"]["employees_missing_from_hrms"]
    e013_rows = dataset.employees[dataset.employees["employee_id"] == "E013"]
    assert len(e013_rows) == 1
    row = e013_rows.iloc[0]
    assert bool(row["has_hrms_record"]) is False
    assert row["comp_annual_inr"] is None or row["comp_annual_inr"] != row["comp_annual_inr"]  # None or NaN
    # Department is still inferred from E013's own activity rows (all HR).
    assert row["department"] == "HR"


def test_e013_activity_survives_in_hours_based_data(dataset):
    e013_activity = dataset.activity[dataset.activity["employee_id"] == "E013"]
    assert len(e013_activity) > 0


def test_e099_has_no_activity_but_keeps_hrms_record(dataset, quality_report):
    assert "E099" in quality_report["employees"]["employees_with_no_activity"]
    e099_rows = dataset.employees[dataset.employees["employee_id"] == "E099"]
    assert len(e099_rows) == 1
    assert bool(e099_rows.iloc[0]["has_activity"]) is False
    assert bool(e099_rows.iloc[0]["has_hrms_record"]) is True


def test_unique_employee_count_after_dedup(quality_report):
    # 15 unique HRMS employee_ids (16 raw records minus the E007 duplicate).
    assert quality_report["employees"]["unique_employees_after_dedup"] == 15


# --- Canonicalization: booleans, apps, task categories -----------------------


@pytest.mark.parametrize("raw", ["TRUE", "true", "1", "yes", "Yes"])
def test_boolean_true_spellings(raw):
    assert canonicalize_boolean(raw) is True


@pytest.mark.parametrize("raw", ["FALSE", "false", "0", "no", "No"])
def test_boolean_false_spellings(raw):
    assert canonicalize_boolean(raw) is False


@pytest.mark.parametrize("raw", ["-", "", "NA", "na"])
def test_boolean_unknown_spellings(raw):
    assert canonicalize_boolean(raw) is None


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("gmail", "Gmail"),
        ("GMAIL", "Gmail"),
        (" Gmail ", "Gmail"),
        ("MS Excel", "Excel"),
        ("Microsoft Excel", "Excel"),
        ("EXCEL", "Excel"),
        ("Sales Force", "Salesforce"),
        ("SFDC", "Salesforce"),
        ("Zoho", "Zoho CRM"),
        ("Zoho CRM", "Zoho CRM"),
    ],
)
def test_app_canonicalization(raw, expected):
    canonical, unmapped = canonicalize_app(raw)
    assert canonical == expected
    assert unmapped is False


@pytest.mark.parametrize("raw", ["-", "", "NA", "na"])
def test_app_sentinel_values_flagged_unknown(raw):
    canonical, unmapped = canonicalize_app(raw)
    assert canonical == "Unknown"
    assert unmapped is True


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("EMAIL TRIAGE", "Email Triage"),
        ("email triage", "Email Triage"),
        ("Recon", "Reconciliation"),
        ("data-entry", "Data Entry"),
        ("DATA ENTRY", "Data Entry"),
        ("Vendor Mgmt", "Vendor Management"),
        ("vendor management", "Vendor Management"),
        ("Vendor Portals", "Vendor Portals"),  # distinct from Vendor Management
        ("Lead-Entry", "Lead Entry"),
    ],
)
def test_task_category_canonicalization(raw, expected):
    canonical, unmapped = canonicalize_task(raw)
    assert canonical == expected
    assert unmapped is False


# --- Timestamp parsing: all 3 confirmed source formats ------------------------


def test_timestamp_slash_format():
    assert _parse_timestamp("21/10/2025 14:44") is not None


def test_timestamp_iso_t_format():
    assert _parse_timestamp("2025-10-17T13:21:23") is not None


def test_timestamp_space_seconds_format():
    assert _parse_timestamp("2025-10-08 13:46:09") is not None


def test_timestamp_space_no_seconds_format():
    assert _parse_timestamp("2025-10-16 15:17") is not None


def test_timestamp_garbage_returns_none():
    assert _parse_timestamp("not-a-date") is None