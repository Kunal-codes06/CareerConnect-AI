"""Tests for job adapters, deduplication, filtering, eligibility, match scoring, and missing/failed APIs."""

from unittest.mock import AsyncMock, patch
import httpx
import pytest

from app.agents.eligibility_agent import EligibilityAgent
from app.agents.job_discovery_agent import JobDiscoveryAgent
from app.agents.job_matching_agent import JobMatchingAgent
from app.integrations.adzuna import AdzunaAdapter
from app.integrations.base import NormalizedJobRecord
from app.integrations.remotive import RemotiveAdapter
from app.models.job import Job
from app.models.profile import Skill, StudentProfile


@pytest.mark.asyncio
async def test_adzuna_missing_keys_returns_unconfigured_without_fake_jobs():
    adapter = AdzunaAdapter()
    res = await adapter.fetch_jobs(query="python", country="India")
    assert res.configured is False
    assert res.status == "unconfigured"
    assert res.jobs == []


@pytest.mark.asyncio
async def test_remotive_adapter_handles_api_failure_gracefully():
    adapter = RemotiveAdapter()
    with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
        mock_get.side_effect = httpx.ConnectError("Network unreachable")
        res = await adapter.fetch_jobs(query="python", force_refresh=True)
    assert res.status == "error"
    assert res.jobs == []


@pytest.mark.asyncio
async def test_remotive_adapter_parses_real_payload():
    adapter = RemotiveAdapter()
    fake_payload = {
        "jobs": [
            {
                "id": 9001,
                "url": "https://remotive.com/remote-jobs/software-dev/python-intern-9001",
                "title": "Python Backend Intern",
                "company_name": "Acme Remote",
                "category": "Software Development",
                "tags": ["Python", "FastAPI"],
                "job_type": "internship",
                "publication_date": "2026-12-01T10:00:00",
                "candidate_required_location": "Worldwide",
                "salary": "",
                "description": "<p>Build REST APIs using Python, FastAPI, and PostgreSQL.</p>",
            }
        ]
    }

    mock_resp = httpx.Response(
        200,
        json=fake_payload,
        request=httpx.Request("GET", RemotiveAdapter.ENDPOINT),
    )
    with patch("httpx.AsyncClient.get", new_callable=AsyncMock, return_value=mock_resp):
        res = await adapter.fetch_jobs(query="python-test-unique", force_refresh=True)

    assert res.status == "ok"
    assert len(res.jobs) == 1
    job = res.jobs[0]
    assert job.source_name == "Remotive"
    assert job.employment_type == "Internship"
    assert job.work_mode == "Remote"
    assert job.salary_display is None  # Never fabricated
    assert "Python" in job.required_skills


def test_job_deduplication_and_search_filters(test_client):
    client, SessionLocal = test_client
    db = SessionLocal()
    try:
        agent = JobDiscoveryAgent()
        rec1 = NormalizedJobRecord(
            external_id="1",
            source_name="Arbeitnow",
            title="Junior ML Engineer",
            company_name="NeuralLabs",
            description="<p>Python and PyTorch ML engineer role</p>",
            description_plain="Python and PyTorch ML engineer role",
            original_url="https://example.com/jobs/ml-1",
            country="India",
            city="Bengaluru",
            location_raw="Bengaluru, India",
            work_mode="Hybrid",
            employment_type="Full-time",
            category="AI and Machine Learning",
            required_skills=["Python", "PyTorch"],
        )
        # Duplicate of rec1
        rec1_dup = NormalizedJobRecord(
            external_id="1-dup",
            source_name="Arbeitnow",
            title="Junior ML Engineer",
            company_name="NeuralLabs",
            description="<p>Python and PyTorch ML engineer role</p>",
            description_plain="Python and PyTorch ML engineer role",
            original_url="https://example.com/jobs/ml-1?utm=ref",
            country="India",
            city="Bengaluru",
            location_raw="Bengaluru, India",
            work_mode="Hybrid",
            employment_type="Full-time",
            category="AI and Machine Learning",
            required_skills=["Python", "PyTorch"],
        )
        rec2 = NormalizedJobRecord(
            external_id="2",
            source_name="Remotive",
            title="Frontend React Intern",
            company_name="WebCraft",
            description="<p>React internship</p>",
            description_plain="React internship",
            original_url="https://example.com/jobs/react-intern",
            country="Worldwide",
            city=None,
            location_raw="Worldwide",
            work_mode="Remote",
            employment_type="Internship",
            category="Web Development",
            required_skills=["React", "JavaScript"],
        )
        agent.upsert_deduplicated_jobs(db, [rec1, rec1_dup, rec2])
        assert db.query(Job).count() == 2
    finally:
        db.close()

    # Filter by work_mode=Remote
    remote_res = client.get("/api/v1/jobs", params={"work_mode": "Remote"})
    assert remote_res.status_code == 200
    assert remote_res.json()["total_count"] == 1
    assert remote_res.json()["jobs"][0]["title"] == "Frontend React Intern"

    # Filter by employment_type=Full-time and country=India
    ft_res = client.get("/api/v1/jobs", params={"employment_type": "Full-time", "country": "India"})
    assert ft_res.status_code == 200
    assert ft_res.json()["total_count"] == 1
    assert ft_res.json()["jobs"][0]["company_name"] == "NeuralLabs"


def test_eligibility_branch_fairness_and_match_score_weights():
    # Candidate from Mechanical Engineering who has Python & ML skills
    profile = StudentProfile(
        user_id=1,
        full_name="Rohan Das",
        email="rohan@example.com",
        country="India",
        degree="B.Tech",
        branch="Mechanical Engineering",
        cgpa_or_percentage="8.2 CGPA",
        experience_level="Fresher",
        years_of_experience=0.5,
        career_preferences={
            "employment_types": ["Full-time", "Internship"],
            "work_modes": ["Remote", "Hybrid"],
            "preferred_countries": ["India"],
            "target_roles": ["ML Engineer"],
        },
        skills=[
            Skill(category="programming_language", name="Python"),
            Skill(category="framework", name="PyTorch"),
            Skill(category="database", name="SQL"),
        ],
    )

    # Job mentions Computer Science, NOT strictly mandatory
    from datetime import datetime, timezone
    soft_branch_job = Job(
        id=10,
        external_id="10",
        source_name="Greenhouse",
        source_job_hash="hash10",
        title="ML Engineer Intern",
        company_name="OpenTech",
        description="Looking for Python and PyTorch skills.",
        description_plain="Looking for Python and PyTorch skills. B.Tech in Computer Science preferred.",
        country="India",
        work_mode="Remote",
        employment_type="Internship",
        category="AI and Machine Learning",
        required_skills=["Python", "PyTorch", "Docker"],
        preferred_skills=[],
        branch_requirements=["Computer Science"],
        degree_requirements="BTECH",
        experience_requirements="0-1 years",
        original_url="https://example.com/10",
        is_active=True,
        last_verified_at=datetime.now(timezone.utc),
    )

    elig = EligibilityAgent().evaluate(profile, soft_branch_job)
    # Should NOT auto-reject just because branch is Mechanical
    assert elig.status != "Not Eligible"
    assert elig.status == "Potentially Eligible"

    # Verify transparent 40/20/15/15/10 scoring
    matcher = JobMatchingAgent()
    scored = matcher.score_job(profile, soft_branch_job)
    assert 0.0 <= scored.match_score <= 100.0
    assert scored.breakdown.weights["technical_skills"] == 0.40
    assert scored.breakdown.weights["educational_qualification"] == 0.20
    assert scored.breakdown.technical_skills == pytest.approx(66.7, abs=0.2)


def test_discover_endpoint_handles_all_sources_without_query_object_crash(test_client):
    client, _ = test_client
    with patch("app.agents.job_discovery_agent.JobDiscoveryAgent.discover_live_jobs", new_callable=AsyncMock) as mock_disc:
        mock_disc.return_value = ([], [])
        resp = client.post(
            "/api/v1/jobs/discover",
            json={"query": "software", "country": "India", "refresh_live": True, "limit": 20},
        )
    assert resp.status_code == 200, resp.text
    assert "jobs" in resp.json()
    assert "total_count" in resp.json()
