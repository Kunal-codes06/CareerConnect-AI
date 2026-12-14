"""Student profile and skill ORM models."""

from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class StudentProfile(Base):
    """Detailed academic, skill, and career preference profile for a user."""

    __tablename__ = "student_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True
    )

    # Personal info
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Educational info
    college_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    degree: Mapped[str | None] = mapped_column(String(120), nullable=True)
    branch: Mapped[str | None] = mapped_column(String(120), index=True, nullable=True)
    current_semester: Mapped[int | None] = mapped_column(Integer, nullable=True)
    graduation_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cgpa_or_percentage: Mapped[str | None] = mapped_column(String(40), nullable=True)

    # Experience
    experience_level: Mapped[str] = mapped_column(
        String(40), default="Fresher", nullable=False
    )
    years_of_experience: Mapped[float] = mapped_column(
        Float, default=0.0, nullable=False
    )
    work_authorization: Mapped[str | None] = mapped_column(String(150), nullable=True)

    # Career preferences stored cleanly as structured JSON
    career_preferences: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "employment_types": ["Internship", "Full-time"],
            "work_modes": ["Remote", "Hybrid", "Onsite"],
            "preferred_countries": ["India"],
            "preferred_cities": [],
            "target_roles": [],
            "expected_salary": None,
        },
        nullable=False,
    )
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    user = relationship("User", back_populates="profile")
    skills = relationship(
        "Skill", back_populates="profile", cascade="all, delete-orphan"
    )


class Skill(Base):
    """Normalized user skill tagged by category."""

    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    profile_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), index=True
    )
    category: Mapped[str] = mapped_column(String(60), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    proficiency: Mapped[str | None] = mapped_column(String(40), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    profile = relationship("StudentProfile", back_populates="skills")
