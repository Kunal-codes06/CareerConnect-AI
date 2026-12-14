"""Uploaded resume files and AI/rule-based resume analysis ORM models."""

from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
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


class ResumeFile(Base):
    """Securely stored user resume metadata and extracted plain text."""

    __tablename__ = "resume_files"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_type: Mapped[str] = mapped_column(String(20), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    extracted_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    parse_status: Mapped[str] = mapped_column(
        String(40), default="parsed", nullable=False
    )
    parse_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_consent_granted: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    ai_consent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    user = relationship("User", back_populates="resumes")
    analyses = relationship(
        "ResumeAnalysis", back_populates="resume", cascade="all, delete-orphan"
    )


class ResumeAnalysis(Base):
    """Stored general resume audit or 'Why Am I Not Getting Shortlisted?' report."""

    __tablename__ = "resume_analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    resume_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("resume_files.id", ondelete="CASCADE"), index=True, nullable=False
    )
    job_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True
    )
    analysis_type: Mapped[str] = mapped_column(
        String(40), default="general", index=True, nullable=False
    )
    job_title_context: Mapped[str | None] = mapped_column(String(255), nullable=True)
    overall_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    section_presence: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    strengths: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    weaknesses: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    missing_sections: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    skill_recommendations: Mapped[list] = mapped_column(
        JSON, default=list, nullable=False
    )
    improvement_suggestions: Mapped[list] = mapped_column(
        JSON, default=list, nullable=False
    )
    project_recommendations: Mapped[list] = mapped_column(
        JSON, default=list, nullable=False
    )
    improved_summary_suggestion: Mapped[str | None] = mapped_column(Text, nullable=True)
    shortlist_report: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    ai_provider_used: Mapped[str] = mapped_column(
        String(50), default="deterministic_fallback", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    user = relationship("User", back_populates="resume_analyses")
    resume = relationship("ResumeFile", back_populates="analyses")
    job = relationship("Job")
