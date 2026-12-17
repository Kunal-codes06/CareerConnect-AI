"""Remotive Public Remote Jobs API adapter (https://remotive.com/api/remote-jobs)."""

from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple

import httpx

from app.integrations.base import AdapterFetchResult, NormalizedJobRecord
from app.utils.text_processing import (
    extract_requirements_from_text,
    extract_skills_from_text,
    infer_category,
    infer_employment_type,
    strip_html,
)


# Respect Remotive TOS guidance (max ~4 requests/day, <=2 req/min) via in-memory TTL cache
_REMOTIVE_CACHE: Dict[str, Tuple[datetime, List[NormalizedJobRecord]]] = {}
_CACHE_TTL = timedelta(hours=6)


class RemotiveAdapter:
    """Adapter for Remotive's public remote jobs endpoint."""

    ENDPOINT = "https://remotive.com/api/remote-jobs"

    async def fetch_jobs(
        self,
        query: str = "",
        category: Optional[str] = None,
        limit: int = 25,
        force_refresh: bool = False,
    ) -> AdapterFetchResult:
        cache_key = f"{query.strip().lower()}|{category or ''}|{limit}"
        now = datetime.now(timezone.utc)

        if not force_refresh and cache_key in _REMOTIVE_CACHE:
            cached_at, cached_jobs = _REMOTIVE_CACHE[cache_key]
            if now - cached_at < _CACHE_TTL:
                return AdapterFetchResult(
                    source="remotive",
                    configured=True,
                    status="cached",
                    message=(
                        f"Returned {len(cached_jobs)} cached remote job(s) from Remotive "
                        "(respecting Remotive rate limits)."
                    ),
                    jobs=cached_jobs,
                )

        params: Dict[str, object] = {"limit": min(max(limit, 1), 50)}
        if query.strip():
            params["search"] = query.strip()
        if category and category.strip():
            params["category"] = category.strip()

        try:
            async with httpx.AsyncClient(
                timeout=10.0,
                headers={"User-Agent": "CareerConnectAI/1.0 (+https://careerconnect.ai)"},
            ) as client:
                resp = await client.get(self.ENDPOINT, params=params)
                resp.raise_for_status()
                payload = resp.json()
        except httpx.HTTPError as exc:
            return AdapterFetchResult(
                source="remotive",
                configured=True,
                status="error",
                message=f"Remotive API unavailable: {str(exc)}",
            )
        except ValueError:
            return AdapterFetchResult(
                source="remotive",
                configured=True,
                status="error",
                message="Remotive returned invalid JSON data.",
            )

        raw_jobs = payload.get("jobs") or []
        if not isinstance(raw_jobs, list):
            return AdapterFetchResult(
                source="remotive",
                configured=True,
                status="error",
                message="Remotive response format was unexpected.",
            )

        jobs: List[NormalizedJobRecord] = []
        for item in raw_jobs:
            if not isinstance(item, dict):
                continue
            title = (item.get("title") or "").strip()
            job_url = (item.get("url") or "").strip()
            if not title or not job_url:
                continue

            company_name = (item.get("company_name") or "Unknown Company").strip()
            raw_desc = item.get("description") or ""
            plain_desc = strip_html(raw_desc)
            loc_req = (item.get("candidate_required_location") or "").strip() or "Worldwide"
            tags = item.get("tags") or []
            salary = (item.get("salary") or "").strip() or None

            degree_req, branch_reqs, exp_req = extract_requirements_from_text(plain_desc)
            skills = extract_skills_from_text(f"{title} {plain_desc}", extra_tags=tags)

            jobs.append(
                NormalizedJobRecord(
                    external_id=str(item.get("id") or job_url),
                    source_name="Remotive",
                    title=title,
                    company_name=company_name,
                    description=raw_desc or plain_desc,
                    description_plain=plain_desc,
                    original_url=job_url,
                    country=loc_req,
                    city=None,
                    location_raw=loc_req,
                    work_mode="Remote",
                    employment_type=infer_employment_type(
                        title, item.get("job_type"), plain_desc
                    ),
                    category=infer_category(title, plain_desc, item.get("category")),
                    required_skills=skills,
                    preferred_skills=[],
                    degree_requirements=degree_req,
                    branch_requirements=branch_reqs,
                    experience_requirements=exp_req,
                    salary_display=salary,
                    salary_min=None,
                    salary_max=None,
                    salary_currency=None,
                    application_deadline=None,
                    publication_date=item.get("publication_date"),
                    last_verified_at=now,
                )
            )

        _REMOTIVE_CACHE[cache_key] = (now, jobs)
        return AdapterFetchResult(
            source="remotive",
            configured=True,
            status="ok",
            message=f"Fetched {len(jobs)} remote job(s) from Remotive.",
            jobs=jobs,
        )
