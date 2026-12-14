"""Eligibility Agent: evaluates candidate eligibility strictly without unfair branch rejection."""

import re
from typing import List, Optional

from pydantic import BaseModel

from app.agents.gemini_client import GeminiClient
from app.models.job import Job
from app.models.profile import StudentProfile
from app.schemas.job import EligibilityAnalysisResponse


class _GeminiEligibilityOutput(BaseModel):
    status: str
    matching_requirements: List[str]
    missing_requirements: List[str]
    mandatory_unmet_conditions: List[str]
    preferred_skills_missing: List[str]
    explanation: str
    suggested_actions: List[str]


class EligibilityAgent:
    """Analyzes candidate profile against job requirements with conservative, transparent rules."""

    def __init__(self) -> None:
        self.gemini = GeminiClient()

    def _parse_cgpa_numeric(self, cgpa_str: Optional[str]) -> Optional[float]:
        if not cgpa_str:
            return None
        match = re.search(r"(\d+(?:\.\d+)?)", cgpa_str)
        if not match:
            return None
        val = float(match.group(1))
        # Normalize percentage > 10 to 10-point scale roughly only for explicit display checks
        return val

    def _extract_min_years(self, exp_text: Optional[str]) -> Optional[float]:
        if not exp_text:
            return None
        lower = exp_text.lower()
        if "fresher" in lower or "entry" in lower or "0" in lower:
            return 0.0
        m = re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:-|to)?\s*\d*\s*years?", lower)
        if m:
            return float(m.group(1))
        return None

    def evaluate(
        self,
        profile: Optional[StudentProfile],
        job: Job,
        use_ai_explanation: bool = False,
    ) -> EligibilityAnalysisResponse:
        if not profile:
            return EligibilityAnalysisResponse(
                job_id=job.id,
                status="Insufficient Information",
                matching_requirements=[],
                missing_requirements=["Complete student profile (degree, branch, skills, experience)"],
                mandatory_unmet_conditions=[],
                preferred_skills_missing=list(job.preferred_skills or []),
                explanation=(
                    "Your student profile is not filled out yet, so eligibility cannot be verified."
                ),
                suggested_actions=["Complete your academic background and skills in My Profile."],
                ai_provider_used="deterministic_engine",
            )

        matching: List[str] = []
        missing: List[str] = []
        mandatory_unmet: List[str] = []
        preferred_missing: List[str] = []
        insufficient_fields: List[str] = []

        user_skills_lower = {s.name.strip().lower(): s.name for s in (profile.skills or [])}
        req_skills = list(job.required_skills or [])
        pref_skills = list(job.preferred_skills or [])

        # 1. Technical skills check
        if req_skills:
            matched_skills = [sk for sk in req_skills if sk.lower() in user_skills_lower]
            unmatched_skills = [sk for sk in req_skills if sk.lower() not in user_skills_lower]
            if matched_skills:
                matching.append(f"Skills matched ({len(matched_skills)}/{len(req_skills)}): {', '.join(matched_skills[:8])}")
            if unmatched_skills:
                missing.append(f"Listed skills not in your profile: {', '.join(unmatched_skills[:8])}")
        else:
            insufficient_fields.append("Job listing did not specify structured required skills")

        for p_sk in pref_skills:
            if p_sk.lower() not in user_skills_lower:
                preferred_missing.append(p_sk)

        # 2. Educational qualification
        if job.degree_requirements:
            if not profile.degree:
                insufficient_fields.append(f"Degree not specified in profile (job mentions {job.degree_requirements})")
            else:
                matching.append(f"Degree provided: {profile.degree} (job mentions {job.degree_requirements})")

        # 3. Branch check: NEVER auto-reject a candidate unless listing explicitly mandates specific branch ONLY
        desc_lower = (job.description_plain or "").lower()
        explicit_branch_mandatory = bool(
            re.search(
                r"(only|strictly|must be from|mandatorily)\s+(computer science|cs/it|cse|ece|mechanical|civil|electrical)",
                desc_lower,
            )
        )
        if job.branch_requirements:
            user_branch_lower = (profile.branch or "").lower()
            if not profile.branch:
                insufficient_fields.append("Academic branch not provided in profile")
            else:
                branch_overlap = any(
                    b.lower() in user_branch_lower or user_branch_lower in b.lower()
                    for b in job.branch_requirements
                )
                if branch_overlap:
                    matching.append(f"Branch aligns with listing ({profile.branch})")
                elif explicit_branch_mandatory:
                    mandatory_unmet.append(
                        f"Listing explicitly restricts branch to: {', '.join(job.branch_requirements)} (your branch: {profile.branch})"
                    )
                else:
                    missing.append(
                        f"Listing mentions {', '.join(job.branch_requirements)} (not marked strictly mandatory for your branch: {profile.branch})"
                    )

        # 4. Experience check
        min_exp_required = self._extract_min_years(job.experience_requirements)
        if min_exp_required is not None:
            user_exp = float(profile.years_of_experience or 0.0)
            if user_exp >= min_exp_required:
                matching.append(f"Experience meets listing requirement ({user_exp} yrs vs {job.experience_requirements})")
            elif min_exp_required - user_exp >= 2.0:
                mandatory_unmet.append(
                    f"Experience requirement: {job.experience_requirements} (your profile shows {user_exp} years)"
                )
            else:
                missing.append(
                    f"Experience slightly below {job.experience_requirements} (your profile: {user_exp} years)"
                )

        # 5. Country & Work Authorization
        if job.work_mode != "Remote" and job.country:
            user_country = (profile.country or "").strip().lower()
            job_country = job.country.strip().lower()
            if not user_country:
                insufficient_fields.append(f"Your country is missing to verify location eligibility for {job.country}")
            elif user_country in job_country or job_country in user_country or "worldwide" in job_country:
                matching.append(f"Location matches ({job.country})")
            else:
                auth_lower = (profile.work_authorization or "").lower()
                if "visa" in desc_lower and "sponsorship" in desc_lower:
                    missing.append(f"Job is in {job.country}; verify visa/work authorization")
                elif not profile.work_authorization:
                    insufficient_fields.append(
                        f"Job is located in {job.country} and your work authorization for that country is not specified"
                    )
                elif job_country not in auth_lower:
                    missing.append(
                        f"Job is in {job.country}; confirm work authorization ({profile.work_authorization})"
                    )

        # 6. CGPA check if explicitly required in job description
        cgpa_req_match = re.search(r"(?:cgpa|gpa)\s*(?:of|>=|>|minimum)?\s*(\d+(?:\.\d+)?)", desc_lower)
        if cgpa_req_match:
            req_cgpa = float(cgpa_req_match.group(1))
            user_cgpa = self._parse_cgpa_numeric(profile.cgpa_or_percentage)
            if user_cgpa is None:
                insufficient_fields.append(f"Job mentions minimum CGPA {req_cgpa}; your CGPA is not entered")
            elif user_cgpa < req_cgpa and user_cgpa <= 10.0:
                mandatory_unmet.append(f"Minimum CGPA {req_cgpa} mentioned; profile shows {profile.cgpa_or_percentage}")
            else:
                matching.append(f"CGPA/score meets mention ({profile.cgpa_or_percentage})")

        # Determine final status conservatively
        if mandatory_unmet:
            status = "Not Eligible"
        elif insufficient_fields and len(matching) == 0:
            status = "Insufficient Information"
        elif insufficient_fields and len(missing) == 0:
            status = "Insufficient Information" if not req_skills else "Potentially Eligible"
        elif missing:
            status = "Potentially Eligible"
        else:
            status = "Eligible"

        suggested_actions: List[str] = []
        if insufficient_fields:
            suggested_actions.append("Fill in missing profile fields: " + "; ".join(insufficient_fields[:2]))
        if missing:
            suggested_actions.append("Address skill/requirement gaps before applying or highlight transferable projects.")
        if not suggested_actions:
            suggested_actions.append("Tailor your resume keywords to mirror the job description and apply via the official link.")

        explanation = (
            f"Status: {status}. "
            f"Matched {len(matching)} area(s), found {len(missing)} gap(s), "
            f"{len(mandatory_unmet)} mandatory unmet condition(s), and {len(insufficient_fields)} missing profile/listing detail(s)."
        )

        provider = "deterministic_engine"
        if use_ai_explanation and self.gemini.is_available:
            prompt = (
                f"Evaluate eligibility neutrally and concisely without inventing requirements.\n"
                f"Candidate: Degree={profile.degree}, Branch={profile.branch}, GradYear={profile.graduation_year}, "
                f"CGPA={profile.cgpa_or_percentage}, Exp={profile.years_of_experience} yrs, Country={profile.country}, "
                f"Auth={profile.work_authorization}, Skills={[s.name for s in (profile.skills or [])]}.\n"
                f"Job: Title={job.title}, Company={job.company_name}, Location={job.location_raw}, WorkMode={job.work_mode}, "
                f"ReqSkills={job.required_skills}, DegreeReq={job.degree_requirements}, ExpReq={job.experience_requirements}.\n"
                f"Deterministic findings: status={status}, matching={matching}, missing={missing}, "
                f"mandatory_unmet={mandatory_unmet}, insufficient={insufficient_fields}.\n"
                f"Keep the status conservative (do not mark Eligible if information is missing, and do not reject solely on branch unless explicitly mandatory)."
            )
            ai_res = self.gemini.generate_structured(prompt, _GeminiEligibilityOutput)
            if ai_res and ai_res.status in {
                "Eligible",
                "Potentially Eligible",
                "Not Eligible",
                "Insufficient Information",
            }:
                provider = "gemini"
                return EligibilityAnalysisResponse(
                    job_id=job.id,
                    status=ai_res.status,
                    matching_requirements=ai_res.matching_requirements,
                    missing_requirements=ai_res.missing_requirements,
                    mandatory_unmet_conditions=ai_res.mandatory_unmet_conditions,
                    preferred_skills_missing=ai_res.preferred_skills_missing,
                    explanation=ai_res.explanation,
                    suggested_actions=ai_res.suggested_actions,
                    ai_provider_used=provider,
                )

        return EligibilityAnalysisResponse(
            job_id=job.id,
            status=status,
            matching_requirements=matching,
            missing_requirements=missing + insufficient_fields,
            mandatory_unmet_conditions=mandatory_unmet,
            preferred_skills_missing=preferred_missing,
            explanation=explanation,
            suggested_actions=suggested_actions,
            ai_provider_used=provider,
        )
