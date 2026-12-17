"""Lever Public Postings API v0 adapter (https://api.lever.co/v0/postings)."""

import asyncio
from datetime import datetime, timezone
from typing import List, Optional, Tuple

import httpx

from app.core.config import get_settings
from app.integrations.base import AdapterFetchResult, NormalizedJobRecord
from app.utils.text_processing import (
    extract_requirements_from_text,
    extract_skills_from_text,
    infer_category,
    infer_employment_type,
    infer_work_mode,
    strip_html,
)


class LeverAdapter:
    """Adapter for permitted public Lever Postings API endpoints."""

    BASE_URL = "https://api.lever.co/v0/postings"

    async def fetch_jobs(
        self,
        company_handles: Optional[List[str]] = None,
        query: str = "",
        limit_per_company: int = 10,
    ) -> AdapterFetchResult:
        settings = get_settings()
        handles = company_handles or settings.lever_boards_list
        if not handles:
            return AdapterFetchResult(
                source="lever",
                configured=False,
                status="unconfigured",
                message="No Lever company handles configured (LEVER_BOARDS).",
            )

        now = datetime.now(timezone.utc)
        q_lower = query.strip().lower()
        all_jobs: List[NormalizedJobRecord] = []
        errors: List[str] = []

        async def _fetch_company(
            client: httpx.AsyncClient, handle: str
        ) -> Tuple[List[NormalizedJobRecord], Optional[str]]:
            url = f"{self.BASE_URL}/{handle}"
            try:
                resp = await client.get(url, params={"mode": "json"})
                if resp.status_code == 404:
                    return [], None
                resp.raise_for_status()
                raw_jobs = resp.json()
            except (httpx.HTTPError, ValueError) as exc:
                return [], f"{handle}: {str(exc)}"

            if not isinstance(raw_jobs, list):
                return [], None

            company_jobs: List[NormalizedJobRecord] = []
            for item in raw_jobs:
                if not isinstance(item, dict):
                    continue
                title = (item.get("text") or "").strip()
                hosted_url = (item.get("hostedUrl") or "").strip()
                if not title or not hosted_url:
                    continue

                cats = item.get("categories") or {}
                loc_raw = (cats.get("location") or item.get("location") or "").strip() or None
                commitment = cats.get("commitment") or item.get("commitment")
                dept = cats.get("department") or item.get("department") or ""
                team = cats.get("team") or item.get("team") or ""
                workplace = (item.get("workplaceType") or "").lower()

                lists_html = "\n".join(
                    f"<h3>{lst.get('text', '')}</h3>{lst.get('content', '')}"
                    for lst in (item.get("lists") or [])
                    if isinstance(lst, dict)
                )
                raw_desc = (item.get("descriptionHtml") or item.get("description") or "") + "\n" + lists_html
                plain_desc = strip_html(raw_desc)

                if q_lower:
                    searchable = f"{title} {handle} {dept} {team} {plain_desc[:600]}".lower()
                    if q_lower not in searchable:
                        continue

                pub_date = None
                created_ms = item.get("createdAt")
                if isinstance(created_ms, (int, float)) and created_ms > 0:
                    pub_date = datetime.fromtimestamp(created_ms / 1000.0, tz=timezone.utc).isoformat()

                remote_flag = True if workplace == "remote" else None
                work_mode = (
                    "Hybrid"
                    if workplace == "hybrid"
                    else infer_work_mode(title, loc_raw, plain_desc, remote_flag=remote_flag)
                )
                degree_req, branch_reqs, exp_req = extract_requirements_from_text(plain_desc)
                skills = extract_skills_from_text(f"{title} {plain_desc}")

                company_jobs.append(
                    NormalizedJobRecord(
                        external_id=f"{handle}:{item.get('id', hosted_url)}",
                        source_name="Lever",
                        title=title,
                        company_name=handle.replace("-", " ").title(),
                        description=raw_desc or plain_desc,
                        description_plain=plain_desc,
                        original_url=hosted_url,
                        country=None,
                        city=loc_raw,
                        location_raw=loc_raw,
                        work_mode=work_mode,
                        employment_type=infer_employment_type(title, commitment, plain_desc),
                        category=infer_category(title, plain_desc, f"{dept} {team}"),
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
                if len(company_jobs) >= limit_per_company:
                    break
            return company_jobs, None

        async with httpx.AsyncClient(timeout=6.0) as client:
            company_results = await asyncio.gather(
                *(_fetch_company(client, handle) for handle in handles[:8])
            )
            for c_jobs, c_err in company_results:
                all_jobs.extend(c_jobs)
                if c_err:
                    errors.append(c_err)

        if not all_jobs and errors:
            return AdapterFetchResult(
                source="lever",
                configured=True,
                status="error",
                message=f"Lever board fetches failed: {'; '.join(errors[:2])}",
            )

        return AdapterFetchResult(
            source="lever",
            configured=True,
            status="ok",
            message=f"Fetched {len(all_jobs)} job(s) from Lever public boards.",
            jobs=all_jobs,
        )
