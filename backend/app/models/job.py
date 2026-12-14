"""Job listing ORM model storing verified jobs from real external sources."""

from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Job(Base):
    """Verified job vacancy retrieved from an external job board or ATS API."""

    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    external_id: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    source_name: Mapped[str] = mapped_column(String(60), index=True, nullable=False)
    source_job_hash: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False
    )

    title: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    company_name: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    description_plain: Mapped[str] = mapped_column(Text, nullable=False)

    country: Mapped[str | None] = mapped_column(String(100), index=True, nullable=True)
    city: Mapped[str | None] = mapped_column(String(120), index=True, nullable=True)
    location_raw: Mapped[str | None] = mapped_column(String(255), nullable=True)

    work_mode: Mapped[str] = mapped_column(
        String(40), default="Unknown", index=True, nullable=False
    )
    employment_type: Mapped[str] = mapped_column(
        String(40), default="Unknown", index=True, nullable=False
    )
    category: Mapped[str] = mapped_column(
        String(100), default="Other", index=True, nullable=False
    )

    required_skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    preferred_skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    degree_requirements: Mapped[str | None] = mapped_column(String(255), nullable=True)
    branch_requirements: Mapped[list] = mapped_column(
        JSON, default=list, nullable=False
    )
    experience_requirements: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    # Never fabricated: remains None / "Not disclosed" unless explicitly provided by source
    salary_display: Mapped[str | None] = mapped_column(String(150), nullable=True)
    salary_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    salary_max: Mapped[float | None] = mapped_column(Float, nullable=True)
    salary_currency: Mapped[str | None] = mapped_column(String(20), nullable=True)
    application_deadline: Mapped[str | None] = mapped_column(String(80), nullable=True)
    publication_date: Mapped[str | None] = mapped_column(String(80), nullable=True)

    original_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_verified_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    saved_entries = relationship(
        "SavedJob", back_populates="job", cascade="all, delete-orphan"
    )
