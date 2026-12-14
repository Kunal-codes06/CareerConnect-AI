"""Resume Analysis Agent: general resume audit & 'Why Am I Not Getting Shortlisted?' engine."""

import re
from typing import Dict, List, Optional, Tuple

from pydantic import BaseModel

from app.agents.gemini_client import GeminiClient
from app.models.job import Job
from app.models.profile import StudentProfile
from app.schemas.resume import RequirementComparisonRow, ShortlistGapReportSchema
from app.utils.text_processing import extract_skills_from_text


class _GeminiGeneralAudit(BaseModel):
    overall_score: float
    strengths: List[str]
    weaknesses: List[str]
    missing_sections: List[str]
    skill_recommendations: List[str]
    improvement_suggestions: List[str]
    project_recommendations: List[str]
    improved_summary_suggestion: str


class _GeminiRequirementRow(BaseModel):
    job_requirement: str
    candidate_evidence: str
    match_status: str  # Matched | Partially Matched | Missing | Not Verifiable


class _GeminiShortlistReport(BaseModel):
    resume_vs_job_match_score: float
    strong_matching_areas: List[str]
    missing_skills: List[str]
    missing_keywords: List[str]
    weak_resume_sections: List[str]
    possible_reasons_not_shortlisted: List[str]
    specific_resume_improvement_suggestions: List[str]
    recommended_projects: List[str]
    interview_preparation_topics: List[str]
    step_by_step_improvement_roadmap: List[str]
    requirement_comparison: List[_GeminiRequirementRow]


class ResumeAnalysisAgent:
    """Analyzes resumes factually without inventing candidate qualifications."""

    def __init__(self) -> None:
        self.gemini = GeminiClient()

    def detect_sections(self, text: str) -> Dict[str, bool]:
        lower = text.lower()
        has_email = bool(re.search(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}", lower))
        has_phone_or_link = bool(
            re.search(r"(\+?\d[\d\s\-]{8,}|github\.com|linkedin\.com)", lower)
        )
        return {
            "contact_information": has_email or has_phone_or_link,
            "professional_summary": any(
                k in lower for k in ["summary", "objective", "profile", "about me"]
            ),
            "education": any(
                k in lower
                for k in ["education", "university", "college", "b.tech", "b.e", "bachelor", "master", "cgpa", "gpa"]
            ),
            "technical_skills": any(
                k in lower for k in ["skills", "technologies", "tech stack", "languages", "tools"]
            ),
            "projects": any(k in lower for k in ["project", "projects"]),
            "internships_or_experience": any(
                k in lower for k in ["experience", "internship", "intern", "employment", "work history"]
            ),
            "certifications": any(
                k in lower for k in ["certification", "certifications", "certificate", "licensed"]
            ),
            "achievements": any(
                k in lower for k in ["achievement", "achievements", "award", "hackathon", "publication"]
            ),
        }

    def analyze_general_resume(
        self,
        resume_text: str,
        profile: Optional[StudentProfile],
        use_gemini: bool,
    ) -> dict:
        sections = self.detect_sections(resume_text)
        extracted_skills = extract_skills_from_text(resume_text)
        word_count = len(resume_text.split())
        has_metrics = bool(re.search(r"\b\d+%|\b\d+x\b|\b\d+\+\b|\$\d+", resume_text))

        # Deterministic transparent scoring
        present_count = sum(1 for v in sections.values() if v)
        score = round(min(100.0, (present_count / len(sections)) * 65.0 + min(25.0, len(extracted_skills) * 2.5) + (10.0 if has_metrics else 0.0)), 1)

        strengths: List[str] = []
        weaknesses: List[str] = []
        missing_sections: List[str] = []

        if sections["contact_information"]:
            strengths.append("Contact information (email/links) is present in the resume.")
        else:
            missing_sections.append("Contact Information (Email, LinkedIn, GitHub)")

        if sections["education"]:
            strengths.append("Education section is clearly identifiable.")
        else:
            missing_sections.append("Education")

        if extracted_skills:
            strengths.append(f"Detected {len(extracted_skills)} technical skills/keywords ({', '.join(extracted_skills[:8])}).")
        else:
            weaknesses.append("Few recognizable technical skills or tools were detected in plain text.")

        if sections["projects"]:
            strengths.append("Projects section is included.")
        else:
            missing_sections.append("Projects")

        if not sections["professional_summary"]:
            missing_sections.append("Professional Summary")
            weaknesses.append("Missing a concise 2-3 line summary tailored to your target role.")

        if not sections["internships_or_experience"]:
            weaknesses.append("No dedicated Internship or Work Experience section detected.")

        if not sections["certifications"]:
            missing_sections.append("Certifications (Optional if relevant)")

        if not sections["achievements"]:
            missing_sections.append("Achievements / Hackathons / Leadership")

        if not has_metrics:
            weaknesses.append("Lack of measurable impact metrics (percentages, latency reductions, user counts, or dataset sizes).")

        if word_count < 150:
            weaknesses.append("Resume text appears short; consider elaborating on project architecture and outcomes.")
        elif word_count > 1200:
            weaknesses.append("Resume length may exceed 2 pages; keep content crisp and scannable.")

        profile_skills = [s.name for s in (profile.skills or [])] if profile else []
        resume_sk_lower = {s.lower() for s in extracted_skills}
        unlisted_profile_skills = [s for s in profile_skills if s.lower() not in resume_sk_lower]

        skill_recs = (
            [f"Include your verified profile skill '{s}' if you have applied it in coursework or projects." for s in unlisted_profile_skills[:5]]
            if unlisted_profile_skills
            else ["Group technical skills into clear categories (Languages, Frameworks, Databases, Tools)."]
        )

        suggestions = [
            "Start each project/experience bullet with an action verb (Built, Designed, Automated, Reduced) followed by measurable impact.",
            "Include direct links to GitHub repositories or live demos for top 2-3 technical projects.",
            "Ensure consistent date formatting, reverse-chronological ordering, and ATS-friendly single-column text layout.",
        ]
        if not has_metrics:
            suggestions.insert(0, "Quantify project outcomes where factual (e.g., API response time, model accuracy, test coverage).")

        branch_label = profile.branch if profile and profile.branch else "your target engineering/career field"
        summary_suggestion = (
            f"Motivated {profile.degree or 'graduate'} candidate in {branch_label} with hands-on experience in "
            f"{', '.join(extracted_skills[:4]) if extracted_skills else 'software development and problem solving'}. "
            f"Seeking an opportunity to contribute clean, reliable solutions while strengthening production engineering skills."
        )

        project_recs = [
            "Build an end-to-end deployed project with authentication, database persistence, automated tests, and a clear README.",
            "Document architecture trade-offs and benchmarks so recruiters can verify technical depth.",
        ]

        ai_provider = "deterministic_fallback"
        if use_gemini and self.gemini.is_available:
            prompt = (
                "You are a senior career coach auditing a candidate's resume.\n"
                "STRICT RULES:\n"
                "1. NEVER invent qualifications, degrees, companies, metrics, or experiences not present in the resume text.\n"
                "2. Provide constructive, factual, actionable feedback.\n"
                "3. Keep overall_score between 0 and 100.\n\n"
                f"Candidate Profile Context: Degree={profile.degree if profile else 'Unknown'}, "
                f"Branch={profile.branch if profile else 'Unknown'}, "
                f"Experience={profile.experience_level if profile else 'Unknown'}.\n"
                f"Resume Text:\n{resume_text[:10000]}"
            )
            ai_res = self.gemini.generate_structured(prompt, _GeminiGeneralAudit)
            if ai_res:
                ai_provider = "gemini"
                return {
                    "overall_score": round(max(0.0, min(100.0, ai_res.overall_score)), 1),
                    "section_presence": sections,
                    "strengths": ai_res.strengths,
                    "weaknesses": ai_res.weaknesses,
                    "missing_sections": ai_res.missing_sections,
                    "skill_recommendations": ai_res.skill_recommendations,
                    "improvement_suggestions": ai_res.improvement_suggestions,
                    "project_recommendations": ai_res.project_recommendations,
                    "improved_summary_suggestion": ai_res.improved_summary_suggestion,
                    "ai_provider_used": ai_provider,
                }

        return {
            "overall_score": score,
            "section_presence": sections,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "missing_sections": missing_sections,
            "skill_recommendations": skill_recs,
            "improvement_suggestions": suggestions,
            "project_recommendations": project_recs,
            "improved_summary_suggestion": summary_suggestion,
            "ai_provider_used": ai_provider,
        }

    def analyze_shortlist_gap(
        self,
        resume_text: str,
        job_title: str,
        job_description: str,
        job_obj: Optional[Job],
        profile: Optional[StudentProfile],
        use_gemini: bool,
    ) -> Tuple[ShortlistGapReportSchema, str]:
        """Perform the 'Why Am I Not Getting Shortlisted?' deep comparison."""
        resume_lower = resume_text.lower()
        resume_skills = extract_skills_from_text(resume_text)
        resume_skills_lower = {s.lower() for s in resume_skills}

        jd_skills = (
            list(job_obj.required_skills or [])
            if job_obj and job_obj.required_skills
            else extract_skills_from_text(job_description)
        )
        if not jd_skills:
            jd_skills = extract_skills_from_text(f"{job_title} {job_description}")

        matched_skills = [s for s in jd_skills if s.lower() in resume_skills_lower]
        missing_skills = [s for s in jd_skills if s.lower() not in resume_skills_lower]

        # Extract salient JD keywords (non-trivial technical / domain terms)
        jd_words = set(re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.-]{2,}\b", job_description.lower()))
        important_domain_terms = [
            "api", "rest", "microservices", "testing", "unit test", "ci/cd", "agile",
            "cloud", "deployment", "scalable", "architecture", "database", "optimization",
            "machine learning", "nlp", "pipeline", "etl", "dashboard", "security",
        ]
        missing_keywords = [
            kw for kw in important_domain_terms
            if kw in job_description.lower() and kw not in resume_lower
        ]
        if not missing_keywords and missing_skills:
            missing_keywords = missing_skills[:6]

        sections = self.detect_sections(resume_text)
        weak_sections: List[str] = []
        if not sections["professional_summary"]:
            weak_sections.append("Professional Summary: missing targeted positioning statement.")
        if not sections["projects"]:
            weak_sections.append("Projects: no clear projects section to demonstrate applied skills.")
        if not sections["internships_or_experience"]:
            weak_sections.append("Experience / Internships: no internship or prior work evidence detected.")
        has_metrics = bool(re.search(r"\b\d+%|\b\d+x\b|\b\d+\+\b", resume_text))
        if not has_metrics:
            weak_sections.append("Achievement Bullet Points: lacks measurable outcomes/metrics.")

        # Build comparison table rows
        comparison_rows: List[RequirementComparisonRow] = []
        for sk in jd_skills[:10]:
            if sk.lower() in resume_skills_lower:
                comparison_rows.append(
                    RequirementComparisonRow(
                        job_requirement=f"Technical skill: {sk}",
                        candidate_evidence=f"Found '{sk}' in uploaded resume text.",
                        match_status="Matched",
                    )
                )
            else:
                comparison_rows.append(
                    RequirementComparisonRow(
                        job_requirement=f"Technical skill: {sk}",
                        candidate_evidence="Not detected in uploaded resume text.",
                        match_status="Missing",
                    )
                )

        # Check experience & education rows
        exp_match = re.search(r"(\d+\+?\s*(?:-|to)?\s*\d*\s*years?)", job_description.lower())
        if exp_match:
            req_exp_str = exp_match.group(1)
            if sections["internships_or_experience"]:
                comparison_rows.append(
                    RequirementComparisonRow(
                        job_requirement=f"Experience mention: {req_exp_str}",
                        candidate_evidence="Experience/Internship section detected; verify exact total duration matches.",
                        match_status="Partially Matched",
                    )
                )
            else:
                comparison_rows.append(
                    RequirementComparisonRow(
                        job_requirement=f"Experience mention: {req_exp_str}",
                        candidate_evidence="No work/internship experience section clearly detected.",
                        match_status="Missing",
                    )
                )

        if any(w in job_description.lower() for w in ["bachelor", "b.tech", "degree", "master", "bca", "mca"]):
            if sections["education"]:
                comparison_rows.append(
                    RequirementComparisonRow(
                        job_requirement="Degree / Educational Qualification",
                        candidate_evidence="Education section present in resume.",
                        match_status="Matched" if (profile and profile.degree) else "Partially Matched",
                    )
                )
            else:
                comparison_rows.append(
                    RequirementComparisonRow(
                        job_requirement="Degree / Educational Qualification",
                        candidate_evidence="Education section not clearly detected in resume.",
                        match_status="Not Verifiable",
                    )
                )

        skill_ratio = (len(matched_skills) / len(jd_skills)) if jd_skills else 0.5
        section_bonus = 20.0 if sections["projects"] else 5.0
        exp_bonus = 15.0 if sections["internships_or_experience"] else 0.0
        metrics_bonus = 10.0 if has_metrics else 0.0
        match_score = round(min(100.0, skill_ratio * 55.0 + section_bonus + exp_bonus + metrics_bonus), 1)

        possible_reasons: List[str] = []
        if missing_skills:
            possible_reasons.append(
                f"These are possible gaps based on the available job description and your resume: "
                f"{len(missing_skills)} skill(s) listed in the job description were not found in your resume ({', '.join(missing_skills[:5])})."
            )
        if not has_metrics:
            possible_reasons.append(
                "Bullet points lack quantified outcomes, making it harder for recruiters to gauge engineering impact."
            )
        if not sections["internships_or_experience"]:
            possible_reasons.append(
                "No internship or work experience section was detected, which may lower ranking against experienced applicants."
            )
        if missing_keywords:
            possible_reasons.append(
                f"ATS keyword alignment could be stronger; job-specific terms like {', '.join(missing_keywords[:5])} are absent."
            )
        if not possible_reasons:
            possible_reasons.append(
                "Core skills overlap well, so shortlisting competition may depend on domain depth, project scale, or applicant volume."
            )

        strong_areas = (
            [f"Resume demonstrates '{s}' requested in the job description." for s in matched_skills[:6]]
            if matched_skills
            else ["Resume formatting is parsable and readable for ATS review."]
        )

        suggestions = [
            f"If you genuinely possess skills such as {', '.join(missing_skills[:4])}, add evidence of them in your Skills and Projects sections."
            if missing_skills
            else "Reorder your top skills so the job's highest-priority stack appears first.",
            "Rewrite weak bullet points using Action + Technology + Measurable Outcome without exaggerating facts.",
            "Tailor your Professional Summary directly to the target role title and primary domain.",
        ]

        projects = [
            f"Build a portfolio project integrating {', '.join((missing_skills or jd_skills)[:3]) or job_title} with unit tests and deployment.",
            "Document system design, trade-offs, and benchmarks in your GitHub README.",
        ]

        interview_topics = [
            f"Core fundamentals and trade-offs of {', '.join(jd_skills[:4]) if jd_skills else job_title}",
            "Deep dive into architecture, debugging, and scaling of your top resume project",
            "Role-relevant problem solving and behavioral STAR stories",
        ]

        roadmap = [
            "Days 1-3: Review missing job requirements and update factual resume bullets & summary.",
            "Days 4-14: Learn and practice the top 1-2 missing technical skills from official documentation.",
            "Days 15-30: Build and deploy a focused project demonstrating those missing skills.",
            "Days 31+: Re-test your updated resume against similar vacancies and prepare interview answers.",
        ]

        report = ShortlistGapReportSchema(
            resume_vs_job_match_score=match_score,
            strong_matching_areas=strong_areas,
            missing_skills=missing_skills,
            missing_keywords=missing_keywords,
            weak_resume_sections=weak_sections or ["No major structural sections missing."],
            possible_reasons_not_shortlisted=possible_reasons,
            specific_resume_improvement_suggestions=suggestions,
            recommended_projects=projects,
            interview_preparation_topics=interview_topics,
            step_by_step_improvement_roadmap=roadmap,
            requirement_comparison=comparison_rows,
        )

        ai_provider = "deterministic_fallback"
        if use_gemini and self.gemini.is_available:
            prompt = (
                "Analyze why a candidate might not be getting shortlisted for the specified job based ONLY on their resume text and the job description.\n"
                "STRICT RULES:\n"
                "1. NEVER claim to know the employer's actual internal rejection reason. Frame reasons carefully as possible gaps based on the available JD and resume.\n"
                "2. NEVER fabricate candidate experience, skills, or achievements.\n"
                "3. For requirement_comparison.match_status use ONLY one of: 'Matched', 'Partially Matched', 'Missing', 'Not Verifiable'.\n\n"
                f"Job Title: {job_title}\n"
                f"Job Description:\n{job_description[:6000]}\n\n"
                f"Candidate Resume:\n{resume_text[:8000]}"
            )
            ai_res = self.gemini.generate_structured(prompt, _GeminiShortlistReport)
            if ai_res:
                ai_provider = "gemini"
                valid_statuses = {"Matched", "Partially Matched", "Missing", "Not Verifiable"}
                rows = [
                    RequirementComparisonRow(
                        job_requirement=r.job_requirement,
                        candidate_evidence=r.candidate_evidence,
                        match_status=r.match_status if r.match_status in valid_statuses else "Not Verifiable",
                    )
                    for r in ai_res.requirement_comparison
                ]
                report = ShortlistGapReportSchema(
                    resume_vs_job_match_score=round(max(0.0, min(100.0, ai_res.resume_vs_job_match_score)), 1),
                    strong_matching_areas=ai_res.strong_matching_areas,
                    missing_skills=ai_res.missing_skills,
                    missing_keywords=ai_res.missing_keywords,
                    weak_resume_sections=ai_res.weak_resume_sections,
                    possible_reasons_not_shortlisted=ai_res.possible_reasons_not_shortlisted,
                    specific_resume_improvement_suggestions=ai_res.specific_resume_improvement_suggestions,
                    recommended_projects=ai_res.recommended_projects,
                    interview_preparation_topics=ai_res.interview_preparation_topics,
                    step_by_step_improvement_roadmap=ai_res.step_by_step_improvement_roadmap,
                    requirement_comparison=rows or comparison_rows,
                )

        return report, ai_provider
