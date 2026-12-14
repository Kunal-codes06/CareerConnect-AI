"""Application tracker and saved jobs schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.job import JobResponse

VALID_APPLICATION_STATUSES = [
    "Saved",
    "Applied",
    "Interview Scheduled",
    "Assessment Pending",
    "Selected",
    "Rejected",
    "Withdrawn",
]


class SaveJobRequest(BaseModel):
    job_id: int
    notes: Optional[str] = Field(default=None, max_length=2000)


class SavedJobResponse(BaseModel):
    id: int
    job_id: int
    notes: Optional[str] = None
    created_at: datetime
    job: JobResponse

    model_config = {"from_attributes": True}


class ApplicationCreateRequest(BaseModel):
    job_id: Optional[int] = None
    company_name: str = Field(..., min_length=1, max_length=200)
    job_role: str = Field(..., min_length=1, max_length=255)
    job_link: Optional[str] = Field(default=None, max_length=1000)
    status: str = Field(default="Applied", max_length=50)
    application_date: Optional[str] = Field(default=None, max_length=40)
    interview_date: Optional[str] = Field(default=None, max_length=40)
    personal_notes: Optional[str] = Field(default=None, max_length=4000)


class ApplicationUpdateRequest(BaseModel):
    status: Optional[str] = Field(default=None, max_length=50)
    application_date: Optional[str] = Field(default=None, max_length=40)
    interview_date: Optional[str] = Field(default=None, max_length=40)
    personal_notes: Optional[str] = Field(default=None, max_length=4000)
    job_link: Optional[str] = Field(default=None, max_length=1000)


class ApplicationResponse(BaseModel):
    id: int
    job_id: Optional[int] = None
    company_name: str
    job_role: str
    job_link: Optional[str] = None
    status: str
    application_date: Optional[str] = None
    interview_date: Optional[str] = None
    personal_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ApplicationAnalyticsResponse(BaseModel):
    total_applications: int
    active_applications: int
    interviews: int
    offers: int
    rejections: int
    status_breakdown: dict
