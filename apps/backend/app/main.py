import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import CORS_ORIGIN
from app.pipeline import run_pipeline
from app.routers import aggregate, assistant, dataset

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("workforce_pulse")

app = FastAPI(title="Workforce Pulse API")

# CORS is locked to the exact configured frontend origin, not "*" — this
# API holds an NVIDIA API key server-side, so it gets the same treatment as
# any production backend even though the dataset itself is not sensitive.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[CORS_ORIGIN, "http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.on_event("startup")
def warm_pipeline_cache():
    # Runs the ingestion/normalization/join pipeline once at boot rather
    # than on the first incoming request, so a data-parsing bug surfaces
    # immediately in the deploy logs instead of as a slow first request.
    result = run_pipeline()
    logger.info(
        "Pipeline loaded: %d activity rows, %d employees, %d resolved employee conflicts",
        len(result.dataset.activity),
        len(result.dataset.employees),
        len(result.dataset.resolved_employee_conflicts),
    )


@app.get("/api/health")
def health():
    return {"status": "ok"}


app.include_router(dataset.router)
app.include_router(aggregate.router)
app.include_router(assistant.router)