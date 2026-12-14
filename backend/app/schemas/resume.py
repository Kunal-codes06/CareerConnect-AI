"""Resume upload, general audit, and 'Why Am I Not Getting Shortlisted?' schemas."""

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class ResumeFileResponse(BaseModel):
    id: int
    original_filename: str
    file_type: str
    file_size_bytes: int
    parse_status: str
    parse_error: Optional[str] = None
    ai_consent_granted: bool
    ai_consent_at: Optional[datetime] = None
    extracted_preview: str = ""
    created_at: datetime


class RequirementComparisonRow(BaseModel):
    job_requirement: str
    candidate_evidence: str
    match_status: str  # Matched | Partially Matched | Missing | Not Verifiable


class ShortlistGapReportSchema(BaseModel):
    resume_vs_job_match_score: float
    strong_matching_areas: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    missing_keywords: List[str] = Field(default_factory=list)
    weak_resume_sections: List[str] = Field(default_factory=list)
    possible_reasons_not_shortlisted: List[str] = Field(default_factory=list)
    specific_resume_improvement_suggestions: List[str] = Field(default_factory=list)
    recommended_projects: List[str] = Field(default_factory=list)
    interview_preparation_topics: List[str] = Field(default_factory=list)
    step_by_step_improvement_roadmap: List[str] = Field(default_factory=list)
    requirement_comparison: List[RequirementComparisonRow] = Field(default_factory=list)
    disclaimer: str = (
        "These are possible gaps based on the available job description and your resume. "
        "CareerConnect AI cannot know the exact reason an employer rejected or did not shortlist a candidate, "
        "and applying these changes does not guarantee shortlisting."
    )


class ResumeAnalysisRequest(BaseModel):
    resume_id: int
    ai_consent: bool = False


class ShortlistAnalysisRequest(BaseModel):
    resume_id: int
    job_id: Optional[int] = None
    custom_job_title: Optional[str] = Field(default=None, max_length=200)
    custom_job_description: Optional[str] = Field(default=None, max_length=15000)
    ai_consent: bool = False


class ResumeAnalysisResponse(BaseModel):
    id: int
    resume_id: int
    job_id: Optional[int] = None
    analysis_type: str
    job_title_context: Optional[str] = None
    overall_score: float
    section_presence: Dict[str, bool] = Field(default_factory=dict)
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    missing_sections: List[str] = Field(default_factory=list)
    skill_recommendations: List[str] = Field(default_factory=list)
    improvement_suggestions: List[str] = Field(default_factory=list)
    project_recommendations: List[str] = Field(default_factory=list)
    improved_summary_suggestion: Optional[str] = None
    shortlist_report: Optional[ShortlistGapReportSchema] = None
    ai_provider_used: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ResumeExportRequest(BaseModel):
    resume_id: int
    approved_summary: str = Field(..., min_length=10, max_length=3000)
    approved_skills_line: str = Field(default="", max_length=2000)
    approved_improvements: List[str] = Field(default_factory=list)
    edited_resume_body: str = Field(..., min_length=20, max_length=50000)
    user_confirmed_truthfulness: bool = False
    format: str = Field(default="docx", pattern="^(docx|txt)$")
