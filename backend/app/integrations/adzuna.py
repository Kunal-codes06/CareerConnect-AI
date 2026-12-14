"""Adzuna Jobs API adapter (https://developer.adzuna.com/)."""

from datetime import datetime, timezone
from typing import Dict, Optional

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

ADZUNA_COUNTRY_MAP: Dict[str, str] = {
    "india": "in",
    "in": "in",
    "united states": "us",
    "usa": "us",
    "us": "us",
    "united kingdom": "gb",
    "uk": "gb",
    "gb": "gb",
    "canada": "ca",
    "ca": "ca",
    "australia": "au",
    "au": "au",
    "germany": "de",
    "de": "de",
    "singapore": "sg",
    "sg": "sg",
    "france": "fr",
    "fr": "fr",
    "netherlands": "nl",
    "nl": "nl",
}

COUNTRY_CURRENCY_MAP: Dict[str, str] = {
    "in": "INR",
    "us": "USD",
    "gb": "GBP",
    "ca": "CAD",
    "au": "AUD",
    "de": "EUR",
    "sg": "SGD",
    "fr": "EUR",
    "nl": "EUR",
}


class AdzunaAdapter:
    """Adapter for Adzuna REST API v1."""

    BASE_URL = "https://api.adzuna.com/v1/api/jobs"

    async def fetch_jobs(
        self,
        query: str = "",
        country: Optional[str] = None,
        city: Optional[str] = None,
        employment_type: Optional[str] = None,
        results_per_page: int = 20,
        page: int = 1,
    ) -> AdapterFetchResult:
        settings = get_settings()
        if not settings.has_adzuna_keys:
            return AdapterFetchResult(
                source="adzuna",
                configured=False,
                status="unconfigured",
                message=(
                    "Adzuna API credentials (ADZUNA_APP_ID and ADZUNA_APP_KEY) are not configured. "
                    "Add them to backend/.env to fetch country-specific vacancies from Adzuna."
                ),
            )

        country_code = "in"
        if country:
            country_code = ADZUNA_COUNTRY_MAP.get(country.strip().lower(), "in")

        params: Dict[str, object] = {
            "app_id": settings.ADZUNA_APP_ID,
            "app_key": settings.ADZUNA_APP_KEY,
            "results_per_page": min(max(results_per_page, 1), 50),
            "content-type": "application/json",
        }
        if query.strip():
            params["what"] = query.strip()
        if city and city.strip():
            params["where"] = city.strip()
        if employment_type == "Full-time":
            params["full_time"] = 1
        elif employment_type == "Part-time":
            params["part_time"] = 1

        url = f"{self.BASE_URL}/{country_code}/search/{page}"
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.get(url, params=params)
                resp.raise_for_status()
                payload = resp.json()
        except httpx.HTTPError as exc:
            return AdapterFetchResult(
                source="adzuna",
                configured=True,
                status="error",
                message=f"Adzuna API request failed: {str(exc)}",
            )
        except ValueError:
            return AdapterFetchResult(
                source="adzuna",
                configured=True,
                status="error",
                message="Adzuna returned invalid JSON data.",
            )

        results = payload.get("results") or []
        if not isinstance(results, list):
            return AdapterFetchResult(
                source="adzuna",
                configured=True,
                status="error",
                message="Adzuna response did not contain a valid results list.",
            )

        now = datetime.now(timezone.utc)
        jobs = []
        currency = COUNTRY_CURRENCY_MAP.get(country_code, "")

        for item in results:
            if not isinstance(item, dict):
                continue
            title = (item.get("title") or "").strip()
            redirect_url = (item.get("redirect_url") or "").strip()
            if not title or not redirect_url:
                continue

            company_obj = item.get("company") or {}
            company_name = (company_obj.get("display_name") or "Unknown Company").strip()
            loc_obj = item.get("location") or {}
            location_raw = (loc_obj.get("display_name") or "").strip() or None
            areas = loc_obj.get("area") or []
            resolved_country = areas[0] if len(areas) >= 1 else country_code.upper()
            resolved_city = areas[-1] if len(areas) >= 2 else (city or None)

            raw_desc = item.get("description") or ""
            plain_desc = strip_html(raw_desc)
            cat_label = (item.get("category") or {}).get("label")

            # Preserve explicit salary only; do not invent or extrapolate
            sal_min = item.get("salary_min")
            sal_max = item.get("salary_max")
            sal_predicted = item.get("salary_is_predicted")
            salary_display = None
            if sal_min is not None or sal_max is not None:
                prefix = f"{currency} " if currency else ""
                suffix = " (estimated by Adzuna)" if str(sal_predicted) == "1" else ""
                if sal_min is not None and sal_max is not None:
                    salary_display = f"{prefix}{int(sal_min):,} - {int(sal_max):,}{suffix}"
                elif sal_min is not None:
                    salary_display = f"{prefix}{int(sal_min):,}+{suffix}"
                else:
                    salary_display = f"Up to {prefix}{int(sal_max):,}{suffix}"

            degree_req, branch_reqs, exp_req = extract_requirements_from_text(plain_desc)
            skills = extract_skills_from_text(f"{title} {plain_desc}")

            jobs.append(
                NormalizedJobRecord(
                    external_id=str(item.get("id") or redirect_url),
                    source_name="Adzuna",
                    title=title,
                    company_name=company_name,
                    description=raw_desc or plain_desc,
                    description_plain=plain_desc,
                    original_url=redirect_url,
                    country=resolved_country,
                    city=resolved_city,
                    location_raw=location_raw,
                    work_mode=infer_work_mode(title, location_raw, plain_desc),
                    employment_type=infer_employment_type(
                        title, item.get("contract_time") or item.get("contract_type"), plain_desc
                    ),
                    category=infer_category(title, plain_desc, cat_label),
                    required_skills=skills,
                    preferred_skills=[],
                    degree_requirements=degree_req,
                    branch_requirements=branch_reqs,
                    experience_requirements=exp_req,
                    salary_display=salary_display,
                    salary_min=float(sal_min) if sal_min is not None else None,
                    salary_max=float(sal_max) if sal_max is not None else None,
                    salary_currency=currency or None,
                    application_deadline=None,
                    publication_date=item.get("created"),
                    last_verified_at=now,
                )
            )

        return AdapterFetchResult(
            source="adzuna",
            configured=True,
            status="ok",
            message=f"Fetched {len(jobs)} verified job(s) from Adzuna.",
            jobs=jobs,
        )
