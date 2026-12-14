"""Transparent Job Match Scoring Engine with configurable category weights."""

import re
from typing import Dict, List, Optional

from app.agents.eligibility_agent import EligibilityAgent
from app.models.job import Job
from app.models.profile import StudentProfile
from app.schemas.job import MatchBreakdown, RecommendedJobResponse


DEFAULT_WEIGHTS: Dict[str, float] = {
    "technical_skills": 0.40,
    "educational_qualification": 0.20,
    "experience": 0.15,
    "job_role_relevance": 0.15,
    "location_preference": 0.10,
}


class JobMatchingAgent:
    """Calculates transparent, weighted 0-100 job match scores with separate eligibility checks."""

    def __init__(self, weights: Optional[Dict[str, float]] = None) -> None:
        self.weights = weights or DEFAULT_WEIGHTS
        self.eligibility_agent = EligibilityAgent()

    def score_job(
        self, profile: Optional[StudentProfile], job: Job
    ) -> RecommendedJobResponse:
        eligibility = self.eligibility_agent.evaluate(profile, job, use_ai_explanation=False)

        if not profile:
            breakdown = MatchBreakdown(
                technical_skills=0.0,
                educational_qualification=0.0,
                experience=0.0,
                job_role_relevance=0.0,
                location_preference=0.0,
                weights=self.weights,
            )
            return RecommendedJobResponse(
                job=job,
                match_score=0.0,
                breakdown=breakdown,
                eligibility=eligibility,
                recommendation_reasons=["Complete your profile to compute personalized match scores."],
            )

        reasons: List[str] = []

        # 1. Technical skills (40%)
        user_skills = {s.name.strip().lower() for s in (profile.skills or [])}
        req_skills = [s.strip().lower() for s in (job.required_skills or []) if s.strip()]
        if req_skills:
            matched = [s for s in req_skills if s in user_skills]
            skills_score = round((len(matched) / len(req_skills)) * 100.0, 1)
            if matched:
                reasons.append(f"Matched {len(matched)}/{len(req_skills)} extracted job skills.")
        else:
            # Neutral baseline when listing lists no extractable technical skills
            skills_score = 50.0 if user_skills else 20.0

        # 2. Educational qualification (20%)
        edu_score = 40.0
        if profile.degree:
            edu_score += 30.0
        if profile.branch:
            if job.branch_requirements:
                b_lower = profile.branch.lower()
                if any(b.lower() in b_lower or b_lower in b.lower() for b in job.branch_requirements):
                    edu_score += 30.0
                    reasons.append(f"Academic branch ({profile.branch}) aligns with role requirements.")
                else:
                    edu_score += 10.0
            else:
                edu_score += 25.0
        edu_score = min(100.0, round(edu_score, 1))

        # 3. Experience (15%)
        exp_score = 70.0
        user_exp = float(profile.years_of_experience or 0.0)
        exp_req = (job.experience_requirements or "").lower()
        if exp_req:
            if "fresher" in exp_req or "entry" in exp_req or "0" in exp_req:
                exp_score = 100.0 if user_exp <= 2.0 else 80.0
                reasons.append("Entry-level / fresher-friendly experience profile.")
            else:
                m = re.search(r"(\d+(?:\.\d+)?)", exp_req)
                if m:
                    req_years = float(m.group(1))
                    if user_exp >= req_years:
                        exp_score = 100.0
                        reasons.append(f"Your experience ({user_exp} yrs) meets the {req_years}+ yrs mention.")
                    elif req_years > 0:
                        exp_score = max(15.0, round((user_exp / req_years) * 100.0, 1))
        elif job.employment_type == "Internship":
            exp_score = 100.0 if user_exp <= 1.5 else 75.0
            reasons.append("Internship opportunity suited for students and freshers.")

        # 4. Job role relevance (15%)
        prefs = profile.career_preferences or {}
        target_roles = [r.lower() for r in (prefs.get("target_roles") or [])]
        pref_types = [t.lower() for t in (prefs.get("employment_types") or [])]
        role_score = 45.0
        title_lower = (job.title or "").lower()
        cat_lower = (job.category or "").lower()

        if any(tr in title_lower or tr in cat_lower for tr in target_roles):
            role_score += 35.0
            reasons.append(f"Role aligns with your target role preference ({job.title}).")
        elif profile.branch:
            branch_words = [w for w in profile.branch.lower().split() if len(w) > 3]
            if any(w in title_lower or w in cat_lower for w in branch_words):
                role_score += 25.0

        if job.employment_type != "Unknown" and job.employment_type.lower() in pref_types:
            role_score += 20.0
        role_score = min(100.0, round(role_score, 1))

        # 5. Location & work mode preference (10%)
        pref_countries = [c.lower() for c in (prefs.get("preferred_countries") or [])]
        pref_cities = [c.lower() for c in (prefs.get("preferred_cities") or [])]
        pref_modes = [m.lower() for m in (prefs.get("work_modes") or [])]
        loc_score = 40.0

        if job.work_mode != "Unknown" and job.work_mode.lower() in pref_modes:
            loc_score += 30.0
        if job.work_mode == "Remote" and "remote" in pref_modes:
            loc_score += 30.0
            reasons.append("Remote work mode matches your preferences.")
        else:
            job_loc_blob = f"{job.country or ''} {job.city or ''} {job.location_raw or ''}".lower()
            if any(c in job_loc_blob for c in pref_countries + pref_cities) or "worldwide" in job_loc_blob:
                loc_score += 30.0
                reasons.append("Location aligns with your preferred countries/cities.")
        loc_score = min(100.0, round(loc_score, 1))

        overall = round(
            skills_score * self.weights["technical_skills"]
            + edu_score * self.weights["educational_qualification"]
            + exp_score * self.weights["experience"]
            + role_score * self.weights["job_role_relevance"]
            + loc_score * self.weights["location_preference"],
            1,
        )

        if eligibility.mandatory_unmet_conditions:
            reasons.append(
                "Note: Mandatory eligibility condition(s) are flagged separately below."
            )

        breakdown = MatchBreakdown(
            technical_skills=skills_score,
            educational_qualification=edu_score,
            experience=exp_score,
            job_role_relevance=role_score,
            location_preference=loc_score,
            weights=self.weights,
        )
        return RecommendedJobResponse(
            job=job,
            match_score=overall,
            breakdown=breakdown,
            eligibility=eligibility,
            recommendation_reasons=reasons or ["General profile and category overlap."],
        )
