"""Student profile management endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.profile import (
    SKILL_CATEGORIES,
    SUPPORTED_BRANCHES,
    StudentProfileResponse,
    StudentProfileUpdate,
)
from app.services.profile_service import (
    get_or_create_profile,
    serialize_profile,
    update_profile,
)

router = APIRouter(prefix="/profile", tags=["Student Profile"])


@router.get("/metadata")
def get_profile_metadata():
    """Return supported educational branches and skill categories."""
    return {
        "branches": SUPPORTED_BRANCHES,
        "skill_categories": SKILL_CATEGORIES,
        "experience_levels": ["Fresher", "Experienced"],
        "employment_types": ["Internship", "Full-time", "Both"],
        "work_modes": ["Remote", "Hybrid", "Onsite"],
    }


@router.get("", response_model=StudentProfileResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve the authenticated user's own profile."""
    profile = get_or_create_profile(db, current_user)
    return serialize_profile(profile)


@router.put("", response_model=StudentProfileResponse)
def update_my_profile(
    payload: StudentProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update the authenticated user's academic, skill, and career preference profile."""
    updated = update_profile(db, current_user, payload)
    return serialize_profile(updated)
