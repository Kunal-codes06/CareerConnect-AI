""""FastAPI application entrypoint for CareerConnect AI."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import (
    advisor,
    applications,
    auth,
    companies,
    dashboard,
    jobs,
    profile,
    resumes,
    skill_gap,
)
from app.core.config import get_settings
from app.core.rate_limit import RateLimitMiddleware
from app.database.session import SessionLocal, init_db
from app.services.company_service import seed_companies_if_empty

logger = logging.getLogger("careerconnect")
settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database schema and reference employer directory on startup."""
    init_db()
    db = SessionLocal()
    try:
        seed_companies_if_empty(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Intelligent global job discovery, transparent match scoring, resume analysis, and career guidance API.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.add_middleware(
    RateLimitMiddleware,
    max_requests=settings.RATE_LIMIT_REQUESTS,
    window_seconds=settings.RATE_LIMIT_WINDOW_SECONDS,
)


@app.exception_handler(Exception)
async def safe_global_exception_handler(_request: Request, exc: Exception):
    """Prevent internal stack traces from leaking to API clients."""
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected internal server error occurred. Please try again."},
    )


@app.get("/health", tags=["System"])
def health_check():
    """Health check endpoint for local verification and deployment probes."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "gemini_configured": settings.has_gemini_key,
        "adzuna_configured": settings.has_adzuna_keys,
    }


api_prefix = settings.API_V1_PREFIX
app.include_router(auth.router, prefix=api_prefix)
app.include_router(profile.router, prefix=api_prefix)
app.include_router(jobs.router, prefix=api_prefix)
app.include_router(companies.router, prefix=api_prefix)
app.include_router(resumes.router, prefix=api_prefix)
app.include_router(skill_gap.router, prefix=api_prefix)
app.include_router(applications.router, prefix=api_prefix)
app.include_router(advisor.router, prefix=api_prefix)
app.include_router(dashboard.router, prefix=api_prefix)
