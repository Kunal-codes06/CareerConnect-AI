"""Base types, cache helpers, and normalization utilities for job source adapters."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Optional


@dataclass
class NormalizedJobRecord:
    """Canonical job representation returned by every external source adapter."""

    external_id: str
    source_name: str
    title: str
    company_name: str
    description: str
    description_plain: str
    original_url: str
    country: Optional[str] = None
    city: Optional[str] = None
    location_raw: Optional[str] = None
    work_mode: str = "Unknown"
    employment_type: str = "Unknown"
    category: str = "Other"
    required_skills: List[str] = field(default_factory=list)
    preferred_skills: List[str] = field(default_factory=list)
    degree_requirements: Optional[str] = None
    branch_requirements: List[str] = field(default_factory=list)
    experience_requirements: Optional[str] = None
    salary_display: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: Optional[str] = None
    application_deadline: Optional[str] = None
    publication_date: Optional[str] = None
    last_verified_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class AdapterFetchResult:
    """Result envelope returned by a job integration adapter."""

    source: str
    configured: bool
    status: str  # ok | unconfigured | error | cached
    message: str
    jobs: List[NormalizedJobRecord] = field(default_factory=list)
