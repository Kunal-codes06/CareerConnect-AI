"""Company recommendation schemas."""

from typing import List, Optional

from pydantic import BaseModel, Field

from app.schemas.job import JobResponse


class CompanyRecommendationResponse(BaseModel):
    id: int
    name: str
    slug: str
    industry: str
    headquarters_country: str
    regions_hiring: List[str] = Field(default_factory=list)
    official_careers_url: str
    ats_provider: Optional[str] = None
    ats_board_token: Optional[str] = None
    relevant_branches: List[str] = Field(default_factory=list)
    relevant_roles: List[str] = Field(default_factory=list)
    common_skills: List[str] = Field(default_factory=list)
    description: Optional[str] = None
    relevance_score: float = 0.0
    relevance_reasons: List[str] = Field(default_factory=list)
    verified_open_vacancies: List[JobResponse] = Field(default_factory=list)
    vacancy_notice: str = (
        "Company recommendations reflect general branch and skill alignment, not a guarantee of active openings unless verified open vacancies are listed below."
    )
