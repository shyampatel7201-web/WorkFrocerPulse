from dataclasses import dataclass
from functools import lru_cache

from app.pipeline.join import NormalizedDataset, build_normalized_dataset
from app.pipeline.load_raw import load_raw_activity, load_raw_employees
from app.pipeline.quality_report import build_quality_report


@dataclass
class PipelineResult:
    dataset: NormalizedDataset
    quality_report: dict


@lru_cache(maxsize=1)
def run_pipeline() -> PipelineResult:
    """Load, normalize, and join both source files once per process.

    Cached as a singleton (lru_cache on a zero-arg function) because the
    source data is static for the lifetime of the process — re-parsing on
    every request would be pure waste for a 539-row dataset that never
    changes underneath a running server.
    """
    raw_activity_rows = load_raw_activity()
    raw_employee_records = load_raw_employees()
    dataset = build_normalized_dataset(raw_activity_rows, raw_employee_records)
    quality_report = build_quality_report(dataset)
    return PipelineResult(dataset=dataset, quality_report=quality_report)