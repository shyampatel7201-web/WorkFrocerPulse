import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BACKEND_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_ROOT.parent.parent
DATA_DIR = REPO_ROOT / "data"

ACTIVITY_CSV_PATH = DATA_DIR / "activity_logs.csv"
EMPLOYEES_JSON_PATH = DATA_DIR / "employees.json"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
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