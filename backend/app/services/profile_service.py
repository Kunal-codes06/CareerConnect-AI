"""Student profile CRUD and completion calculation service."""

from sqlalchemy.orm import Session

from app.models.profile import Skill, StudentProfile
from app.models.user import User
from app.schemas.profile import StudentProfileResponse, StudentProfileUpdate


def calculate_profile_completion(profile: StudentProfile) -> int:
    """Compute a factual 0-100 completion percentage from filled profile sections."""
    checks = [
        bool(profile.full_name),
        bool(profile.country),
        bool(profile.city),
        bool(profile.college_name),
        bool(profile.degree),
        bool(profile.branch),
        profile.graduation_year is not None,
        bool(profile.cgpa_or_percentage),
        bool(profile.skills and len(profile.skills) > 0),
        bool((profile.career_preferences or {}).get("target_roles")),
    ]
    return int(round((sum(1 for c in checks if c) / len(checks)) * 100))


def serialize_profile(profile: StudentProfile) -> StudentProfileResponse:
    return StudentProfileResponse(
        id=profile.id,
        user_id=profile.user_id,
        full_name=profile.full_name,
        email=profile.email,
        country=profile.country,
        state=profile.state,
        city=profile.city,
        college_name=profile.college_name,
        degree=profile.degree,
        branch=profile.branch,
        current_semester=profile.current_semester,
        graduation_year=profile.graduation_year,
        cgpa_or_percentage=profile.cgpa_or_percentage,
        experience_level=profile.experience_level,
        years_of_experience=profile.years_of_experience,
        work_authorization=profile.work_authorization,
        career_preferences=profile.career_preferences or {},
        bio=profile.bio,
        skills=profile.skills or [],
        profile_completion_percentage=calculate_profile_completion(profile),
        created_at=profile.created_at,
        updated_at=profile.updated_at,
    )


def get_or_create_profile(db: Session, user: User) -> StudentProfile:
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
    if profile:
        return profile
    profile = StudentProfile(
        user_id=user.id,
        full_name=user.full_name,
        email=user.email,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


def update_profile(
    db: Session, user: User, payload: StudentProfileUpdate
) -> StudentProfile:
    profile = get_or_create_profile(db, user)
    profile.full_name = payload.full_name
    profile.email = str(payload.email)
    profile.country = payload.country
    profile.state = payload.state
    profile.city = payload.city
    profile.college_name = payload.college_name
    profile.degree = payload.degree
    profile.branch = payload.branch
    profile.current_semester = payload.current_semester
    profile.graduation_year = payload.graduation_year
    profile.cgpa_or_percentage = payload.cgpa_or_percentage
    profile.experience_level = payload.experience_level
    profile.years_of_experience = payload.years_of_experience
    profile.work_authorization = payload.work_authorization
    profile.career_preferences = payload.career_preferences.model_dump()
    profile.bio = payload.bio

    # Replace skills cleanly
    db.query(Skill).filter(Skill.profile_id == profile.id).delete()
    seen = set()
    for sk in payload.skills:
        clean_name = sk.name.strip()
        if not clean_name:
            continue
        key = (sk.category.strip().lower(), clean_name.lower())
        if key in seen:
            continue
        seen.add(key)
        db.add(
            Skill(
                profile_id=profile.id,
                category=sk.category.strip(),
                name=clean_name,
                proficiency=sk.proficiency or "Intermediate",
            )
        )

    db.commit()
    db.refresh(profile)
    return profile
