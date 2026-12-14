"""Arbeitnow Public Job Board API adapter (https://www.arbeitnow.com/api/job-board-api)."""

from datetime import datetime, timezone
from typing import List, Optional

import httpx

from app.integrations.base import AdapterFetchResult, NormalizedJobRecord
from app.utils.text_processing import (
    extract_requirements_from_text,
    extract_skills_from_text,
    infer_category,
    infer_employment_type,
    infer_work_mode,
    strip_html,
)


class ArbeitnowAdapter:
    """Adapter for Arbeitnow's public job-board JSON API."""

    ENDPOINT = "https://www.arbeitnow.com/api/job-board-api"

    async def fetch_jobs(
        self,
        query: str = "",
        visa_sponsorship: Optional[bool] = None,
        limit: int = 30,
    ) -> AdapterFetchResult:
        params = {}
        if visa_sponsorship is True:
            params["visa_sponsorship"] = "true"

        try:
            async with httpx.AsyncClient(
                timeout=15.0,
                headers={"User-Agent": "CareerConnectAI/1.0"},
            ) as client:
                resp = await client.get(self.ENDPOINT, params=params)
                resp.raise_for_status()
                payload = resp.json()
        except httpx.HTTPError as exc:
            return AdapterFetchResult(
                source="arbeitnow",
                configured=True,
                status="error",
                message=f"Arbeitnow API unavailable: {str(exc)}",
            )
        except ValueError:
            return AdapterFetchResult(
                source="arbeitnow",
                configured=True,
                status="error",
                message="Arbeitnow returned invalid JSON data.",
            )

        raw_jobs = payload.get("data") or []
        if not isinstance(raw_jobs, list):
            return AdapterFetchResult(
                source="arbeitnow",
                configured=True,
                status="error",
                message="Arbeitnow response did not include a valid data array.",
            )

        now = datetime.now(timezone.utc)
        q_lower = query.strip().lower()
        jobs: List[NormalizedJobRecord] = []

        for item in raw_jobs:
            if not isinstance(item, dict):
                continue
            title = (item.get("title") or "").strip()
            job_url = (item.get("url") or "").strip()
            if not title or not job_url:
                continue

            raw_desc = item.get("description") or ""
            plain_desc = strip_html(raw_desc)
            company_name = (item.get("company_name") or "Unknown Company").strip()
            tags = item.get("tags") or []

            if q_lower:
                searchable = f"{title} {company_name} {' '.join(tags)} {plain_desc[:600]}".lower()
                if q_lower not in searchable:
                    continue

            loc_raw = (item.get("location") or "").strip() or None
            remote_flag = item.get("remote")
            job_types = item.get("job_types") or []
            raw_type = ", ".join(str(t) for t in job_types) if job_types else None

            pub_date = None
            created_ts = item.get("created_at")
            if isinstance(created_ts, (int, float)) and created_ts > 0:
                pub_date = datetime.fromtimestamp(created_ts, tz=timezone.utc).isoformat()

            degree_req, branch_reqs, exp_req = extract_requirements_from_text(plain_desc)
            skills = extract_skills_from_text(f"{title} {plain_desc}", extra_tags=tags)

            jobs.append(
                NormalizedJobRecord(
                    external_id=str(item.get("slug") or job_url),
                    source_name="Arbeitnow",
                    title=title,
                    company_name=company_name,
                    description=raw_desc or plain_desc,
                    description_plain=plain_desc,
                    original_url=job_url,
                    country="Europe / Remote" if remote_flag else None,
                    city=loc_raw,
                    location_raw=loc_raw,
                    work_mode=infer_work_mode(title, loc_raw, plain_desc, remote_flag=remote_flag),
                    employment_type=infer_employment_type(title, raw_type, plain_desc),
                    category=infer_category(title, plain_desc, " ".join(str(t) for t in tags)),
                    required_skills=skills,
                    preferred_skills=[],
                    degree_requirements=degree_req,
                    branch_requirements=branch_reqs,
                    experience_requirements=exp_req,
                    salary_display=None,
                    salary_min=None,
                    salary_max=None,
                    salary_currency=None,
                    application_deadline=None,
                    publication_date=pub_date,
                    last_verified_at=now,
                )
            )
            if len(jobs) >= limit:
                break

        return AdapterFetchResult(
            source="arbeitnow",
            configured=True,
            status="ok",
            message=f"Fetched {len(jobs)} job(s) from Arbeitnow.",
            jobs=jobs,
        )
