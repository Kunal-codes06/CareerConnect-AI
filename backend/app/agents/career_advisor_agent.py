"""Conversational AI Career Advisor Agent grounded in real profile, jobs, and resume data."""

from typing import List, Optional, Tuple

from app.agents.gemini_client import GeminiClient
from app.models.chat import ChatHistory
from app.models.company import Company
from app.models.job import Job
from app.models.profile import StudentProfile
from app.models.resume import ResumeAnalysis


class CareerAdvisorAgent:
    """Provides grounded, honest career guidance without inventing vacancies or hiring claims."""

    def __init__(self) -> None:
        self.gemini = GeminiClient()

    def _missing_profile_questions(self, profile: Optional[StudentProfile]) -> List[str]:
        if not profile:
            return [
                "What degree and academic branch are you pursuing or have you completed?",
                "Which technical skills and programming languages are you most comfortable with?",
                "Are you looking for internships, full-time roles, or remote opportunities?",
            ]
        questions: List[str] = []
        if not profile.branch:
            questions.append("Which academic branch or specialization are you in?")
        if not profile.skills:
            questions.append("Could you list your top 3-5 programming languages, tools, or technical skills?")
        prefs = profile.career_preferences or {}
        if not prefs.get("target_roles"):
            questions.append("Which specific job roles (e.g., ML Engineer, Backend Developer, Data Analyst) are you targeting?")
        return questions

    def respond(
        self,
        user_message: str,
        profile: Optional[StudentProfile],
        recent_jobs: List[Job],
        recommended_companies: List[Company],
        latest_resume_analysis: Optional[ResumeAnalysis],
        chat_history: List[ChatHistory],
        use_gemini: bool,
    ) -> Tuple[str, List[str], str]:
        follow_ups = self._missing_profile_questions(profile)
        msg_lower = user_message.lower()

        skills_list = [s.name for s in (profile.skills or [])] if profile else []
        branch = profile.branch if profile and profile.branch else "Not specified"
        degree = profile.degree if profile and profile.degree else "Not specified"
        exp_level = profile.experience_level if profile else "Fresher"

        jobs_summary = [
            f"- {j.title} at {j.company_name} ({j.location_raw or j.work_mode}, Source: {j.source_name})"
            for j in recent_jobs[:6]
        ]
        company_names = [c.name for c in recommended_companies[:8]]

        if use_gemini and self.gemini.is_available:
            history_lines = "\n".join(
                f"{h.role.upper()}: {h.content}" for h in chat_history[-6:]
            )
            resume_ctx = "Not included or not analyzed yet."
            if latest_resume_analysis:
                resume_ctx = (
                    f"Latest Resume Score: {latest_resume_analysis.overall_score}/100. "
                    f"Strengths: {latest_resume_analysis.strengths[:3]}. "
                    f"Weaknesses: {latest_resume_analysis.weaknesses[:3]}."
                )

            prompt = (
                "You are CareerConnect AI's Career Advisor.\n"
                "STRICT GROUNDING RULES:\n"
                "1. NEVER invent live job vacancies, salaries, deadlines, or claim a company is currently hiring unless it is explicitly in the Verified Jobs list below.\n"
                "2. Distinguish general employer recommendations from verified open vacancies.\n"
                "3. Never guarantee job selection or shortlisting.\n"
                "4. If critical profile details are missing, politely ask 1-2 clarifying follow-up questions.\n\n"
                f"USER PROFILE:\nDegree={degree}, Branch={branch}, Experience={exp_level} "
                f"({profile.years_of_experience if profile else 0} yrs), Country={profile.country if profile else 'Unknown'}, "
                f"Skills={skills_list}, Preferences={profile.career_preferences if profile else {}}\n\n"
                f"VERIFIED JOBS IN DATABASE ({len(recent_jobs)} shown):\n"
                + ("\n".join(jobs_summary) if jobs_summary else "None currently fetched. Recommend the user click 'Fetch Live Jobs' in Find Jobs.")
                + f"\n\nRELEVANT EMPLOYER DIRECTORY (General recommendations, not live vacancy claims):\n{company_names}\n\n"
                + f"AUTHORIZED RESUME CONTEXT:\n{resume_ctx}\n\n"
                + f"RECENT CHAT HISTORY:\n{history_lines}\n\n"
                + f"USER QUESTION:\n{user_message}"
            )
            ai_reply = self.gemini.generate_text(prompt)
            if ai_reply:
                return ai_reply, follow_ups[:2], "gemini"

        # Deterministic, grounded fallback when Gemini is unavailable or consent not enabled
        reply_parts: List[str] = []

        if "company" in msg_lower or "companies" in msg_lower or "hire" in msg_lower:
            reply_parts.append(
                f"Based on your branch (**{branch}**) and skills ({', '.join(skills_list[:6]) or 'not listed yet'}), "
                f"relevant employers in our directory include: **{', '.join(company_names) if company_names else 'Microsoft, Google, Amazon, NVIDIA, TCS, Infosys'}**.\n\n"
                "*Note: These are general employer recommendations based on typical branch/role alignment, not claims of active vacancies unless verified on Find Jobs.*"
            )
        elif "shortlist" in msg_lower or "resume" in msg_lower:
            if latest_resume_analysis:
                reply_parts.append(
                    f"Your latest resume audit scored **{latest_resume_analysis.overall_score}/100**.\n"
                    f"- **Key Strengths:** {'; '.join(latest_resume_analysis.strengths[:2]) or 'Parsable format'}\n"
                    f"- **Top Improvement Areas:** {'; '.join(latest_resume_analysis.weaknesses[:3]) or 'Tailor keywords to target job descriptions'}\n\n"
                    "Use the **Why Am I Not Getting Shortlisted?** tool inside Resume Analyzer to compare your resume line-by-line against a real job vacancy."
                )
            else:
                reply_parts.append(
                    "Upload your PDF or DOCX resume in **Resume Analyzer** to get a section-by-section audit and run the **Why Am I Not Getting Shortlisted?** comparison against real job listings."
                )
        elif "skill" in msg_lower or "learn" in msg_lower or "project" in msg_lower or "roadmap" in msg_lower:
            reply_parts.append(
                f"For **{branch}** ({exp_level}), focus on building 2 deployed projects that pair core fundamentals with testing and clean documentation.\n"
                "Open **Skill Gap Analysis** to generate a customized 7/30/60/90-day roadmap prioritized directly from retrieved job descriptions."
            )
        elif "job" in msg_lower or "internship" in msg_lower or "eligible" in msg_lower:
            if jobs_summary:
                reply_parts.append(
                    "Here are verified listings currently stored from external sources in your workspace:\n"
                    + "\n".join(jobs_summary[:4])
                    + "\n\nOpen **Recommended Jobs** to view transparent category match scores and eligibility breakdowns for each listing."
                )
            else:
                reply_parts.append(
                    "No live job listings are cached in your local database yet. Go to **Find Jobs** and click **Fetch Live Jobs** to retrieve verified openings from Remotive, Arbeitnow, Greenhouse, Lever, or Adzuna."
                )
        else:
            reply_parts.append(
                f"I'm ready to help with your career plan (Degree: **{degree}**, Branch: **{branch}**, Skills: **{len(skills_list)}**).\n"
                "You can ask me about suitable roles for your branch, company recommendations, resume gaps, project ideas, interview prep, or eligibility for fetched jobs."
            )

        if follow_ups:
            reply_parts.append(
                "\n**To give you more accurate guidance:**\n- " + "\n- ".join(follow_ups[:2])
            )

        return "\n\n".join(reply_parts), follow_ups[:2], "deterministic_fallback"
