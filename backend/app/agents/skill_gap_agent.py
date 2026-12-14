"""Skill Gap & Career Roadmap Agent grounded in real job descriptions and reliable URLs."""

from collections import Counter
from typing import Dict, List, Optional

from pydantic import BaseModel

from app.agents.gemini_client import GeminiClient
from app.models.job import Job
from app.models.profile import StudentProfile
from app.schemas.skill_gap import LearningResourceItem


# Verified, authoritative, stable learning resource URLs only
RELIABLE_RESOURCES_CATALOG: Dict[str, LearningResourceItem] = {
    "python": LearningResourceItem(
        title="The Official Python Tutorial",
        provider="Python Software Foundation",
        url="https://docs.python.org/3/tutorial/",
        skill_area="Python",
    ),
    "fastapi": LearningResourceItem(
        title="FastAPI Official User Guide",
        provider="FastAPI",
        url="https://fastapi.tiangolo.com/tutorial/",
        skill_area="FastAPI",
    ),
    "react": LearningResourceItem(
        title="React Official Documentation & Learn",
        provider="React / Meta",
        url="https://react.dev/learn",
        skill_area="React",
    ),
    "javascript": LearningResourceItem(
        title="MDN JavaScript Guide",
        provider="MDN Web Docs",
        url="https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
        skill_area="JavaScript",
    ),
    "sql": LearningResourceItem(
        title="PostgreSQL Tutorial",
        provider="PostgreSQL Global Development Group",
        url="https://www.postgresql.org/docs/current/tutorial.html",
        skill_area="SQL / Databases",
    ),
    "pytorch": LearningResourceItem(
        title="PyTorch Official Tutorials",
        provider="PyTorch Foundation",
        url="https://pytorch.org/tutorials/",
        skill_area="PyTorch",
    ),
    "scikit-learn": LearningResourceItem(
        title="scikit-learn User Guide",
        provider="scikit-learn",
        url="https://scikit-learn.org/stable/user_guide.html",
        skill_area="Machine Learning",
    ),
    "machine learning": LearningResourceItem(
        title="Kaggle Learn Courses (Intro to ML & Pandas)",
        provider="Kaggle",
        url="https://www.kaggle.com/learn",
        skill_area="Machine Learning / Data Science",
    ),
    "docker": LearningResourceItem(
        title="Docker Get Started Guide",
        provider="Docker Docs",
        url="https://docs.docker.com/get-started/",
        skill_area="Docker",
    ),
    "aws": LearningResourceItem(
        title="AWS Skill Builder & Getting Started",
        provider="Amazon Web Services",
        url="https://aws.amazon.com/getting-started/",
        skill_area="Cloud Computing (AWS)",
    ),
    "git": LearningResourceItem(
        title="Pro Git Book (Official)",
        provider="Git SCM",
        url="https://git-scm.com/book/en/v2",
        skill_area="Git",
    ),
    "cybersecurity": LearningResourceItem(
        title="OWASP Top Ten Web Application Security Risks",
        provider="OWASP Foundation",
        url="https://owasp.org/www-project-top-ten/",
        skill_area="Cybersecurity",
    ),
}

ROLE_BASELINE_SKILLS: Dict[str, List[str]] = {
    "ai": ["Python", "SQL", "PyTorch", "Scikit-learn", "Pandas", "NumPy", "Machine Learning", "Docker", "Git", "FastAPI"],
    "machine learning": ["Python", "SQL", "PyTorch", "Scikit-learn", "Pandas", "NumPy", "Machine Learning", "Docker", "Git", "REST API"],
    "data science": ["Python", "SQL", "Pandas", "NumPy", "Scikit-learn", "Data Science", "Power BI", "Git"],
    "data analyst": ["SQL", "Python", "Excel", "Power BI", "Tableau", "Pandas", "Data Analytics"],
    "software": ["Python", "Java", "SQL", "Git", "REST API", "Docker", "PostgreSQL", "CI/CD", "Linux"],
    "web": ["JavaScript", "TypeScript", "React", "HTML", "CSS", "Node.js", "SQL", "Git", "REST API"],
    "cybersecurity": ["Linux", "Network Security", "Cybersecurity", "Python", "Git", "SQL", "Docker"],
    "cloud": ["AWS", "Docker", "Kubernetes", "Linux", "Terraform", "CI/CD", "Python", "Git"],
    "devops": ["Docker", "Kubernetes", "Linux", "CI/CD", "Terraform", "AWS", "Git", "Python"],
}

FRAMEWORKS_SET = {"react", "next.js", "angular", "vue.js", "node.js", "express", "fastapi", "django", "flask", "spring boot", "pytorch", "tensorflow", "scikit-learn", "keras", "langchain"}
TOOLS_SET = {"docker", "kubernetes", "git", "github", "linux", "aws", "azure", "gcp", "terraform", "jenkins", "power bi", "tableau", "excel", "ci/cd"}
LANGUAGES_SET = {"python", "java", "javascript", "typescript", "c++", "c#", "c", "go", "rust", "sql", "r", "kotlin", "swift"}


class _GeminiRoadmapOutput(BaseModel):
    learning_priorities: List[str]
    roadmap_7_day: List[str]
    roadmap_30_day: List[str]
    roadmap_60_day: List[str]
    roadmap_90_day: List[str]
    recommended_projects: List[str]


class SkillGapAgent:
    """Compares user skills against real job market demand and builds a 7/30/60/90-day roadmap."""

    def __init__(self) -> None:
        self.gemini = GeminiClient()

    def analyze(
        self,
        profile: Optional[StudentProfile],
        target_role: str,
        relevant_jobs: List[Job],
        use_gemini: bool = False,
    ) -> dict:
        user_skills = [s.name for s in (profile.skills or [])] if profile else []
        user_skills_lower = {s.lower() for s in user_skills}

        # Aggregate real skills from retrieved job descriptions
        skill_counter: Counter[str] = Counter()
        for job in relevant_jobs:
            for sk in (job.required_skills or []) + (job.preferred_skills or []):
                skill_counter[sk] += 1

        if skill_counter:
            prioritized_market_skills = [sk for sk, _ in skill_counter.most_common(18)]
        else:
            # Grounded domain baseline when no live jobs are stored for that role yet
            role_lower = target_role.lower()
            prioritized_market_skills = []
            for key, skills in ROLE_BASELINE_SKILLS.items():
                if key in role_lower:
                    prioritized_market_skills = skills
                    break
            if not prioritized_market_skills:
                prioritized_market_skills = ROLE_BASELINE_SKILLS["software"]

        possessed = [sk for sk in prioritized_market_skills if sk.lower() in user_skills_lower]
        missing_all = [sk for sk in prioritized_market_skills if sk.lower() not in user_skills_lower]

        missing_languages = [sk for sk in missing_all if sk.lower() in LANGUAGES_SET]
        missing_frameworks = [sk for sk in missing_all if sk.lower() in FRAMEWORKS_SET]
        missing_tools = [sk for sk in missing_all if sk.lower() in TOOLS_SET]
        missing_technical = [
            sk for sk in missing_all
            if sk.lower() not in LANGUAGES_SET and sk.lower() not in FRAMEWORKS_SET and sk.lower() not in TOOLS_SET
        ]

        priorities = [
            f"Priority {idx + 1}: {sk}" + (f" (requested in {skill_counter[sk]} job listing(s))" if skill_counter.get(sk) else "")
            for idx, sk in enumerate(missing_all[:6])
        ] or ["Strengthen depth in your existing stack with production-grade projects and testing."]

        top_focus = missing_all[:4] if missing_all else (user_skills[:3] or ["Core Fundamentals"])
        roadmap_7 = [
            f"Day 1-2: Audit your baseline and set up a clean Git workflow for {target_role}.",
            f"Day 3-5: Follow official documentation for {top_focus[0]} and solve 5 foundational exercises.",
            f"Day 6-7: Build a minimal working prototype using {top_focus[0]} and push to GitHub with tests.",
        ]
        roadmap_30 = [
            f"Weeks 1-2: Master core concepts of {', '.join(top_focus[:2])} through hands-on mini-tasks.",
            "Weeks 3-4: Integrate database persistence, error handling, and clean API/UI structure into one capstone project.",
            "End of Day 30: Update your resume with factual project outcomes and re-run CareerConnect AI Match Check.",
        ]
        roadmap_60 = [
            f"Days 31-45: Add intermediate stack skills ({', '.join(top_focus[2:4]) if len(top_focus) > 2 else 'Docker, CI/CD, and automated testing'}).",
            "Days 46-60: Deploy your project publicly, write architecture documentation, and review 10 real job descriptions.",
        ]
        roadmap_90 = [
            "Days 61-75: Practice technical interviews, DSA/system design, and mock Q&A grounded in your project code.",
            "Days 76-90: Apply selectively to well-matched internships/full-time roles and track feedback in Application Tracker.",
        ]

        projects = [
            f"Project 1: End-to-End {target_role} Application incorporating {', '.join(top_focus[:3])} with automated tests.",
            "Project 2: Performance & Evaluation Benchmark demonstrating measurable accuracy/latency trade-offs.",
        ]

        # Match reliable curated URLs
        resources: List[LearningResourceItem] = []
        seen_urls = set()
        for sk in missing_all + prioritized_market_skills:
            key = sk.lower()
            if key in RELIABLE_RESOURCES_CATALOG:
                item = RELIABLE_RESOURCES_CATALOG[key]
                if item.url not in seen_urls:
                    resources.append(item)
                    seen_urls.add(item.url)
            if len(resources) >= 6:
                break
        if not resources:
            resources = [
                RELIABLE_RESOURCES_CATALOG["python"],
                RELIABLE_RESOURCES_CATALOG["git"],
                RELIABLE_RESOURCES_CATALOG["sql"],
            ]

        ai_provider = "deterministic_fallback"
        if use_gemini and self.gemini.is_available:
            prompt = (
                f"Create a realistic, structured 7/30/60/90-day skill roadmap for target role '{target_role}'.\n"
                f"Candidate possesses: {user_skills}\n"
                f"Missing skills prioritized from {len(relevant_jobs)} retrieved job descriptions: {missing_all}\n"
                f"Keep steps concrete, honest, and achievable for a student or job seeker."
            )
            ai_res = self.gemini.generate_structured(prompt, _GeminiRoadmapOutput)
            if ai_res:
                ai_provider = "gemini"
                priorities = ai_res.learning_priorities or priorities
                roadmap_7 = ai_res.roadmap_7_day or roadmap_7
                roadmap_30 = ai_res.roadmap_30_day or roadmap_30
                roadmap_60 = ai_res.roadmap_60_day or roadmap_60
                roadmap_90 = ai_res.roadmap_90_day or roadmap_90
                projects = ai_res.recommended_projects or projects

        return {
            "target_role": target_role,
            "jobs_analyzed_count": len(relevant_jobs),
            "possessed_skills": possessed,
            "missing_technical_skills": missing_technical,
            "missing_tools": missing_tools,
            "missing_frameworks": missing_frameworks,
            "recommended_languages": missing_languages,
            "learning_priorities": priorities,
            "roadmap_7_day": roadmap_7,
            "roadmap_30_day": roadmap_30,
            "roadmap_60_day": roadmap_60,
            "roadmap_90_day": roadmap_90,
            "recommended_projects": projects,
            "learning_resources": [r.model_dump() for r in resources],
            "ai_provider_used": ai_provider,
        }
