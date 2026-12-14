"""Company recommendation endpoints (distinct from live vacancies)."""

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.profile import StudentProfile
from app.models.user import User
from app.schemas.company import CompanyRecommendationResponse
from app.services.company_service import recommend_companies_for_profile

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.get("/recommendations", response_model=List[CompanyRecommendationResponse])
def get_company_recommendations(
    branch: Optional[str] = Query(default=None),
    country: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return personalized employer recommendations and any verified open vacancies found in DB."""
    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == current_user.id)
        .first()
    )
    return recommend_companies_for_profile(
        db=db,
        profile=profile,
        branch_filter=branch,
        country_filter=country,
    )
