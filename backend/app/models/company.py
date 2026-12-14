"""Company reference directory ORM model (distinguished from live job vacancies)."""

from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Company(Base):
    """Employer reference profile for branch/skill-based company discovery."""

    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(180), unique=True, index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(180), unique=True, index=True, nullable=False)
    industry: Mapped[str] = mapped_column(String(120), nullable=False)
    headquarters_country: Mapped[str] = mapped_column(String(100), nullable=False)
    regions_hiring: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    official_careers_url: Mapped[str] = mapped_column(String(500), nullable=False)
    ats_provider: Mapped[str | None] = mapped_column(String(40), nullable=True)
    ats_board_token: Mapped[str | None] = mapped_column(String(120), nullable=True)
    relevant_branches: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    relevant_roles: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    common_skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
