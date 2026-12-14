"""Greenhouse Public Job Board API v1 adapter (https://boards-api.greenhouse.io)."""

import asyncio
import html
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


class GreenhouseAdapter:
    """Adapter for permitted public Greenhouse Job Board endpoints."""

    BASE_URL = "https://boards-api.greenhouse.io/v1/boards"

    async def fetch_jobs(
        self,
        board_tokens: Optional[List[str]] = None,
        query: str = "",
        limit_per_board: int = 10,
    ) -> AdapterFetchResult:
        settings = get_settings()
        tokens = board_tokens or settings.greenhouse_boards_list
        if not tokens:
            return AdapterFetchResult(
                source="greenhouse",
                configured=False,
                status="unconfigured",
                message="No Greenhouse board tokens configured (GREENHOUSE_BOARDS).",
            )

        now = datetime.now(timezone.utc)
        q_lower = query.strip().lower()
        all_jobs: List[NormalizedJobRecord] = []
        errors: List[str] = []

        async def _fetch_board(
            client: httpx.AsyncClient, token: str
        ) -> Tuple[List[NormalizedJobRecord], Optional[str]]:
            url = f"{self.BASE_URL}/{token}/jobs"
            try:
                resp = await client.get(url, params={"content": "true"})
                if resp.status_code == 404:
                    return [], None
                resp.raise_for_status()
                payload = resp.json()
            except (httpx.HTTPError, ValueError) as exc:
                return [], f"{token}: {str(exc)}"

            raw_jobs = payload.get("jobs") or []
            if not isinstance(raw_jobs, list):
                return [], None

            board_jobs: List[NormalizedJobRecord] = []
            for item in raw_jobs:
                if not isinstance(item, dict):
                    continue
                title = (item.get("title") or "").strip()
                abs_url = (item.get("absolute_url") or "").strip()
                if not title or not abs_url:
                    continue

                raw_content = html.unescape(item.get("content") or "")
                plain_desc = strip_html(raw_content)
                loc_raw = ((item.get("location") or {}).get("name") or "").strip() or None
                depts = [
                    d.get("name", "")
                    for d in (item.get("departments") or [])
                    if isinstance(d, dict) and d.get("name")
                ]

                if q_lower:
                    searchable = f"{title} {token} {' '.join(depts)} {plain_desc[:600]}".lower()
                    if q_lower not in searchable:
                        continue

                degree_req, branch_reqs, exp_req = extract_requirements_from_text(plain_desc)
                skills = extract_skills_from_text(f"{title} {plain_desc}")

                board_jobs.append(
                    NormalizedJobRecord(
                        external_id=f"{token}:{item.get('id', abs_url)}",
                        source_name="Greenhouse",
                        title=title,
                        company_name=token.replace("-", " ").title(),
                        description=raw_content or plain_desc,
                        description_plain=plain_desc,
                        original_url=abs_url,
                        country=None,
                        city=loc_raw,
                        location_raw=loc_raw,
                        work_mode=infer_work_mode(title, loc_raw, plain_desc),
                        employment_type=infer_employment_type(title, None, plain_desc),
                        category=infer_category(title, plain_desc, " ".join(depts)),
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
                        publication_date=item.get("updated_at"),
                        last_verified_at=now,
                    )
                )
                if len(board_jobs) >= limit_per_board:
                    break
            return board_jobs, None

        async with httpx.AsyncClient(timeout=8.0) as client:
            board_results = await asyncio.gather(
                *(_fetch_board(client, token) for token in tokens[:8])
            )
            for b_jobs, b_err in board_results:
                all_jobs.extend(b_jobs)
                if b_err:
                    errors.append(b_err)

        if not all_jobs and errors:
            return AdapterFetchResult(
                source="greenhouse",
                configured=True,
                status="error",
                message=f"Greenhouse board fetches failed: {'; '.join(errors[:2])}",
            )

        return AdapterFetchResult(
            source="greenhouse",
            configured=True,
            status="ok",
            message=f"Fetched {len(all_jobs)} job(s) from Greenhouse public boards.",
            jobs=all_jobs,
        )
