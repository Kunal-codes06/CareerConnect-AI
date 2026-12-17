"""Job Discovery Agent: orchestrates live job adapters, deduplication, and search queries."""

import asyncio
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from app.integrations.adzuna import AdzunaAdapter
from app.integrations.arbeitnow import ArbeitnowAdapter
from app.integrations.base import AdapterFetchResult, NormalizedJobRecord
from app.integrations.greenhouse import GreenhouseAdapter
from app.integrations.lever import LeverAdapter
from app.integrations.remotive import RemotiveAdapter
from app.models.job import Job
from app.models.profile import StudentProfile
from app.schemas.job import SourceStatusItem
from app.utils.text_processing import compute_job_hash


class JobDiscoveryAgent:
    """Discovers genuine job listings from permitted external sources and deduplicates them."""

    def __init__(self) -> None:
        self.adzuna = AdzunaAdapter()
        self.remotive = RemotiveAdapter()
        self.arbeitnow = ArbeitnowAdapter()
        self.greenhouse = GreenhouseAdapter()
        self.lever = LeverAdapter()

    def build_profile_search_query(self, profile: Optional[StudentProfile]) -> str:
        """Derive a sensible default query from the user's branch, target roles, or skills."""
        if not profile:
            return "software"
        prefs = profile.career_preferences or {}
        target_roles = prefs.get("target_roles") or []
        if target_roles:
            return str(target_roles[0])
        if profile.branch:
            branch_lower = profile.branch.lower()
            if "artificial intelligence" in branch_lower or "machine learning" in branch_lower:
                return "machine learning"
            if "computer science" in branch_lower or "information technology" in branch_lower:
                return "software engineer"
            if "electronics" in branch_lower or "electrical" in branch_lower:
                return "embedded"
            if "mechanical" in branch_lower:
                return "mechanical"
            if "civil" in branch_lower:
                return "civil"
            if "bca" in branch_lower or "mca" in branch_lower:
                return "developer"
        if profile.skills:
            return profile.skills[0].name
        return "software"

    async def discover_live_jobs(
        self,
        db: Session,
        query: str = "",
        country: Optional[str] = None,
        city: Optional[str] = None,
        employment_type: Optional[str] = None,
        sources: Optional[List[str]] = None,
        force_refresh: bool = False,
    ) -> Tuple[List[Job], List[SourceStatusItem]]:
        """Query selected external adapters concurrently, deduplicate, and persist verified listings."""
        selected = {s.lower() for s in sources} if sources else {
            "adzuna", "remotive", "arbeitnow", "greenhouse", "lever"
        }

        tasks = []
        if "adzuna" in selected:
            tasks.append(
                self.adzuna.fetch_jobs(
                    query=query,
                    country=country,
                    city=city,
                    employment_type=employment_type,
                )
            )
        if "remotive" in selected:
            tasks.append(
                self.remotive.fetch_jobs(
                    query=query,
                    force_refresh=force_refresh,
                )
            )
        if "arbeitnow" in selected:
            tasks.append(self.arbeitnow.fetch_jobs(query=query))
        if "greenhouse" in selected:
            tasks.append(self.greenhouse.fetch_jobs(query=query))
        if "lever" in selected:
            tasks.append(self.lever.fetch_jobs(query=query))

        raw_results = (
            await asyncio.gather(*tasks, return_exceptions=True) if tasks else []
        )

        statuses: List[SourceStatusItem] = []
        normalized_records: List[NormalizedJobRecord] = []

        for res in raw_results:
            if isinstance(res, Exception):
                statuses.append(
                    SourceStatusItem(
                        source="external_source",
                        configured=True,
                        status="error",
                        fetched_count=0,
                        message=f"Source fetch failed unexpectedly: {str(res)}",
                    )
                )
                continue
            statuses.append(
                SourceStatusItem(
                    source=res.source,
                    configured=res.configured,
                    status=res.status,
                    fetched_count=len(res.jobs),
                    message=res.message,
                )
            )
            normalized_records.extend(res.jobs)

        persisted = self.upsert_deduplicated_jobs(db, normalized_records)
        return persisted, statuses

    def upsert_deduplicated_jobs(
        self, db: Session, records: List[NormalizedJobRecord]
    ) -> List[Job]:
        """Deduplicate normalized job records by hash and upsert in batch."""
        if not records:
            return []

        deduped_by_hash: Dict[str, NormalizedJobRecord] = {}
        for rec in records:
            job_hash = compute_job_hash(
                rec.title, rec.company_name, rec.original_url, rec.location_raw
            )
            if job_hash not in deduped_by_hash:
                deduped_by_hash[job_hash] = rec

        hashes = list(deduped_by_hash.keys())
        existing_rows = (
            db.query(Job).filter(Job.source_job_hash.in_(hashes)).all()
        )
        existing_by_hash: Dict[str, Job] = {
            row.source_job_hash: row for row in existing_rows
        }

        now = datetime.now(timezone.utc)
        saved_jobs: List[Job] = []
        new_jobs: List[Job] = []

        for job_hash, rec in deduped_by_hash.items():
            existing = existing_by_hash.get(job_hash)
            if existing:
                existing.description = rec.description
                existing.description_plain = rec.description_plain
                existing.work_mode = rec.work_mode
                existing.employment_type = rec.employment_type
                existing.category = rec.category
                existing.required_skills = rec.required_skills
                existing.preferred_skills = rec.preferred_skills
                existing.degree_requirements = rec.degree_requirements
                existing.branch_requirements = rec.branch_requirements
                existing.experience_requirements = rec.experience_requirements
                existing.salary_display = rec.salary_display
                existing.salary_min = rec.salary_min
                existing.salary_max = rec.salary_max
                existing.salary_currency = rec.salary_currency
                existing.application_deadline = rec.application_deadline
                existing.publication_date = rec.publication_date
                existing.is_active = True
                existing.last_verified_at = now
                saved_jobs.append(existing)
            else:
                new_job = Job(
                    external_id=rec.external_id,
                    source_name=rec.source_name,
                    source_job_hash=job_hash,
                    title=rec.title,
                    company_name=rec.company_name,
                    description=rec.description,
                    description_plain=rec.description_plain,
                    country=rec.country,
                    city=rec.city,
                    location_raw=rec.location_raw,
                    work_mode=rec.work_mode,
                    employment_type=rec.employment_type,
                    category=rec.category,
                    required_skills=rec.required_skills,
                    preferred_skills=rec.preferred_skills,
                    degree_requirements=rec.degree_requirements,
                    branch_requirements=rec.branch_requirements,
                    experience_requirements=rec.experience_requirements,
                    salary_display=rec.salary_display,
                    salary_min=rec.salary_min,
                    salary_max=rec.salary_max,
                    salary_currency=rec.salary_currency,
                    application_deadline=rec.application_deadline,
                    publication_date=rec.publication_date,
                    original_url=rec.original_url,
                    is_active=True,
                    last_verified_at=now,
                )
                new_jobs.append(new_job)
                saved_jobs.append(new_job)

        if new_jobs:
            db.add_all(new_jobs)
        db.commit()
        return saved_jobs
