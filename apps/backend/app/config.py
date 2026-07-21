import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BACKEND_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_ROOT.parent.parent
DATA_DIR = REPO_ROOT / "data"

ACTIVITY_CSV_PATH = DATA_DIR / "activity_logs.csv"
EMPLOYEES_JSON_PATH = DATA_DIR / "employees.json"

# NVIDIA NIM: OpenAI-compatible endpoint (https://integrate.api.nvidia.com/v1).
# NVIDIA_MODEL must be a model in NVIDIA's catalog that supports tool/function
# calling - meta/llama-3.1-70b-instruct is a known-good default; check
# build.nvidia.com if you swap it for something else.
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_MODEL = os.getenv("NVIDIA_MODEL", "meta/llama-3.1-70b-instruct")
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
CORS_ORIGIN = os.getenv("CORS_ORIGIN", "http://localhost:5173")
PORT = int(os.getenv("PORT", "8000"))

# Business assumptions, documented here so they are visible from one place
# and referenced identically by the pipeline, the dashboard methodology
# tooltips, and the README.
DEFAULT_HOURS_PER_DAY = 9.0
DEFAULT_WORKING_DAYS_PER_MONTH = 22.0
HOURLY_TO_ANNUAL_HOURS_PER_DAY = 8.0
HOURLY_TO_ANNUAL_DAYS_PER_MONTH = 22.0
DURATION_MIN_MINUTES = 0  # exclusive lower bound
DURATION_MAX_MINUTES = 180  # inclusive upper bound