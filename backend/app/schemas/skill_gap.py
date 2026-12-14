"""Skill gap and roadmap schemas."""

from datetime import datetime
from typing import List

from pydantic import BaseModel, Field


class LearningResourceItem(BaseModel):
    title: str
    provider: str
    url: str
    skill_area: str


class SkillGapRequest(BaseModel):
    target_role: str = Field(..., min_length=2, max_length=150)
    ai_consent: bool = False


class SkillGapReportResponse(BaseModel):
    id: int
    target_role: str
    jobs_analyzed_count: int
    possessed_skills: List[str] = Field(default_factory=list)
    missing_technical_skills: List[str] = Field(default_factory=list)
    missing_tools: List[str] = Field(default_factory=list)
    missing_frameworks: List[str] = Field(default_factory=list)
    recommended_languages: List[str] = Field(default_factory=list)
    learning_priorities: List[str] = Field(default_factory=list)
    roadmap_7_day: List[str] = Field(default_factory=list)
    roadmap_30_day: List[str] = Field(default_factory=list)
    roadmap_60_day: List[str] = Field(default_factory=list)
    roadmap_90_day: List[str] = Field(default_factory=list)
    recommended_projects: List[str] = Field(default_factory=list)
    learning_resources: List[LearningResourceItem] = Field(default_factory=list)
    ai_provider_used: str
    created_at: datetime

    model_config = {"from_attributes": True}
