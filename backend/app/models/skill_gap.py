"""Skill gap analysis and roadmap ORM model."""

from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class SkillGapReport(Base):
    """Personalized skill gap report and 7/30/60/90-day career roadmap."""

    __tablename__ = "skill_gap_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    target_role: Mapped[str] = mapped_column(String(150), nullable=False)
    jobs_analyzed_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    possessed_skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    missing_technical_skills: Mapped[list] = mapped_column(
        JSON, default=list, nullable=False
    )
    missing_tools: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    missing_frameworks: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    recommended_languages: Mapped[list] = mapped_column(
        JSON, default=list, nullable=False
    )
    learning_priorities: Mapped[list] = mapped_column(
        JSON, default=list, nullable=False
    )
    roadmap_7_day: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    roadmap_30_day: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    roadmap_60_day: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    roadmap_90_day: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    recommended_projects: Mapped[list] = mapped_column(
        JSON, default=list, nullable=False
    )
    learning_resources: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    ai_provider_used: Mapped[str] = mapped_column(
        String(50), default="deterministic_fallback", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    user = relationship("User", back_populates="skill_gap_reports")
