"""Curated company directory seeding and branch/skill-based company recommendation service."""

from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.job import Job
from app.models.profile import StudentProfile
from app.schemas.company import CompanyRecommendationResponse


CURATED_COMPANIES = [
    {
        "name": "Google",
        "slug": "google",
        "industry": "Cloud, AI & Consumer Technology",
        "headquarters_country": "United States",
        "regions_hiring": ["India", "United States", "United Kingdom", "Germany", "Singapore", "Remote"],
        "official_careers_url": "https://www.google.com/about/careers/applications/",
        "ats_provider": "custom",
        "ats_board_token": None,
        "relevant_branches": ["Computer Science Engineering", "Artificial Intelligence and Machine Learning", "Information Technology", "Electronics and Communication", "MCA"],
        "relevant_roles": ["Software Engineer", "ML Engineer", "Data Scientist", "Cloud Engineer", "STEP Intern"],
        "common_skills": ["Python", "C++", "Java", "Go", "Machine Learning", "TensorFlow", "SQL", "Algorithms"],
        "description": "Global technology leader hiring across software engineering, AI research, cloud infrastructure, and hardware.",
    },
    {
        "name": "Microsoft",
        "slug": "microsoft",
        "industry": "Enterprise Software, Cloud & AI",
        "headquarters_country": "United States",
        "regions_hiring": ["India", "United States", "United Kingdom", "Canada", "Germany"],
        "official_careers_url": "https://careers.microsoft.com/",
        "ats_provider": "custom",
        "ats_board_token": None,
        "relevant_branches": ["Computer Science Engineering", "Artificial Intelligence and Machine Learning", "Information Technology", "Electronics and Communication", "MCA", "BCA"],
        "relevant_roles": ["Software Development Engineer", "Applied Scientist", "Data & Applied Scientist", "Cloud Solutions Engineer", "SWE Intern"],
        "common_skills": ["C#", "Python", "C++", "Java", "Azure", "PyTorch", "SQL", "React", "TypeScript"],
        "description": "Builds Azure, Copilot AI, developer tools, and enterprise platforms with major engineering hubs in India (Hyderabad, Bengaluru, Noida) and globally.",
    },
    {
        "name": "Amazon",
        "slug": "amazon",
        "industry": "Cloud Computing, E-Commerce & AI",
        "headquarters_country": "United States",
        "regions_hiring": ["India", "United States", "United Kingdom", "Germany", "Canada"],
        "official_careers_url": "https://www.amazon.jobs/",
        "ats_provider": "custom",
        "ats_board_token": None,
        "relevant_branches": ["Computer Science Engineering", "Artificial Intelligence and Machine Learning", "Information Technology", "Electronics and Communication", "MCA", "BBA"],
        "relevant_roles": ["SDE I", "SDE Intern", "Applied Scientist", "Data Engineer", "Business Analyst", "Cloud Support Associate"],
        "common_skills": ["Java", "Python", "AWS", "SQL", "Distributed Systems", "Machine Learning", "Data Analytics"],
        "description": "Operates AWS and global retail technology platforms with large fresher and internship programs across India and worldwide.",
    },
    {
        "name": "NVIDIA",
        "slug": "nvidia",
        "industry": "AI Computing, GPUs & Semiconductors",
        "headquarters_country": "United States",
        "regions_hiring": ["India", "United States", "Germany", "United Kingdom"],
        "official_careers_url": "https://www.nvidia.com/en-us/about-nvidia/careers/",
        "ats_provider": "custom",
        "ats_board_token": None,
        "relevant_branches": ["Artificial Intelligence and Machine Learning", "Computer Science Engineering", "Electronics and Communication", "Electrical Engineering"],
        "relevant_roles": ["Deep Learning Engineer", "System Software Engineer", "ASIC / VLSI Engineer", "Embedded Systems Intern"],
        "common_skills": ["C++", "Python", "PyTorch", "CUDA", "Deep Learning", "Linux", "Verilog", "Embedded Systems"],
        "description": "Pioneers GPU accelerated computing, deep learning frameworks, robotics, and semiconductor engineering.",
    },
    {
        "name": "IBM",
        "slug": "ibm",
        "industry": "Enterprise AI, Hybrid Cloud & Consulting",
        "headquarters_country": "United States",
        "regions_hiring": ["India", "United States", "United Kingdom", "Germany", "Canada"],
        "official_careers_url": "https://www.ibm.com/careers",
        "ats_provider": "custom",
        "ats_board_token": None,
        "relevant_branches": ["Computer Science Engineering", "Artificial Intelligence and Machine Learning", "Information Technology", "Electronics and Communication", "BCA", "MCA", "BBA"],
        "relevant_roles": ["Associate System Engineer", "AI Engineer", "Data Scientist", "Cloud Consultant", "Cybersecurity Analyst"],
        "common_skills": ["Python", "Java", "SQL", "Docker", "Kubernetes", "Machine Learning", "Linux", "Cloud Computing"],
        "description": "Enterprise AI and hybrid cloud provider with widespread campus and experienced hiring across India and global offices.",
    },
    {
        "name": "TCS (Tata Consultancy Services)",
        "slug": "tcs",
        "industry": "IT Services & Digital Consulting",
        "headquarters_country": "India",
        "regions_hiring": ["India", "United States", "United Kingdom", "Europe", "Singapore"],
        "official_careers_url": "https://www.tcs.com/careers",
        "ats_provider": "custom",
        "ats_board_token": None,
        "relevant_branches": ["Computer Science Engineering", "Artificial Intelligence and Machine Learning", "Information Technology", "Electronics and Communication", "Electrical Engineering", "Mechanical Engineering", "Civil Engineering", "BCA", "MCA", "B.Com"],
        "relevant_roles": ["Assistant System Engineer", "TCS Digital / Prime Developer", "Data Analyst", "Cloud Engineer", "Business Analyst"],
        "common_skills": ["Java", "Python", "SQL", "JavaScript", "Spring Boot", "AWS", "Power BI", "Git"],
        "description": "One of India's largest IT employers hiring across engineering branches, BCA/MCA, and commerce/management graduates.",
    },
    {
        "name": "Infosys",
        "slug": "infosys",
        "industry": "IT Services, AI & Digital Transformation",
        "headquarters_country": "India",
        "regions_hiring": ["India", "United States", "United Kingdom", "Australia", "Germany"],
        "official_careers_url": "https://www.infosys.com/careers/",
        "ats_provider": "custom",
        "ats_board_token": None,
        "relevant_branches": ["Computer Science Engineering", "Artificial Intelligence and Machine Learning", "Information Technology", "Electronics and Communication", "Electrical Engineering", "Mechanical Engineering", "BCA", "MCA"],
        "relevant_roles": ["Systems Engineer", "Specialist Programmer", "Digital Specialist Engineer", "Data Analyst"],
        "common_skills": ["Python", "Java", "SQL", "React", "Angular", "Spring Boot", "Machine Learning", "Git"],
        "description": "Global digital services firm offering entry-level Systems Engineer, Specialist Programmer, and internship pathways.",
    },
    {
        "name": "Accenture",
        "slug": "accenture",
        "industry": "Technology Consulting & AI Services",
        "headquarters_country": "Ireland",
        "regions_hiring": ["India", "United States", "United Kingdom", "Germany", "Singapore"],
        "official_careers_url": "https://www.accenture.com/in-en/careers",
        "ats_provider": "custom",
        "ats_board_token": None,
        "relevant_branches": ["Computer Science Engineering", "Artificial Intelligence and Machine Learning", "Information Technology", "Electronics and Communication", "BBA", "B.Com", "BCA", "MCA"],
        "relevant_roles": ["Associate Software Engineer", "Data & AI Analyst", "Cloud Analyst", "Business Analyst", "Security Analyst"],
        "common_skills": ["Python", "Java", "SQL", "Power BI", "AWS", "Azure", "Excel", "REST API"],
        "description": "Global consulting firm recruiting freshers and experienced talent across software engineering, analytics, cloud, and business consulting.",
    },
    {
        "name": "Wipro",
        "slug": "wipro",
        "industry": "IT Services & Engineering",
        "headquarters_country": "India",
        "regions_hiring": ["India", "United States", "United Kingdom", "Europe"],
        "official_careers_url": "https://careers.wipro.com/",
        "ats_provider": "custom",
        "ats_board_token": None,
        "relevant_branches": ["Computer Science Engineering", "Information Technology", "Electronics and Communication", "Electrical Engineering", "Mechanical Engineering", "BCA", "MCA"],
        "relevant_roles": ["Project Engineer", "Data Engineer", "Cybersecurity Analyst", "Embedded Software Engineer"],
        "common_skills": ["Java", "Python", "SQL", "Linux", "C", "Network Security", "Cloud Computing"],
        "description": "Major Indian IT and engineering services employer with national fresher hiring programs.",
    },
    {
        "name": "Databricks",
        "slug": "databricks",
        "industry": "Data Intelligence & Generative AI Platform",
        "headquarters_country": "United States",
        "regions_hiring": ["India", "United States", "United Kingdom", "Netherlands", "Germany"],
        "official_careers_url": "https://www.databricks.com/company/careers",
        "ats_provider": "greenhouse",
        "ats_board_token": "databricks",
        "relevant_branches": ["Computer Science Engineering", "Artificial Intelligence and Machine Learning", "Information Technology"],
        "relevant_roles": ["Software Engineer", "ML Engineer", "Solutions Architect", "Data Engineer"],
        "common_skills": ["Python", "Scala", "SQL", "Spark", "Machine Learning", "Distributed Systems", "Kubernetes", "AWS"],
        "description": "Unified data and AI platform company with an active public Greenhouse careers board.",
    },
    {
        "name": "Stripe",
        "slug": "stripe",
        "industry": "Fintech & Developer Infrastructure",
        "headquarters_country": "United States",
        "regions_hiring": ["India", "United States", "United Kingdom", "Ireland", "Singapore", "Remote"],
        "official_careers_url": "https://stripe.com/jobs",
        "ats_provider": "greenhouse",
        "ats_board_token": "stripe",
        "relevant_branches": ["Computer Science Engineering", "Information Technology", "MCA"],
        "relevant_roles": ["Software Engineer", "Backend Engineer", "Frontend Engineer", "New Grad SWE", "SWE Intern"],
        "common_skills": ["Python", "Ruby", "Java", "Go", "TypeScript", "React", "SQL", "REST API"],
        "description": "Global financial infrastructure platform with engineering offices in Bengaluru and worldwide.",
    },
    {
        "name": "Larsen & Toubro (L&T)",
        "slug": "larsen-toubro",
        "industry": "Core Engineering, Infrastructure & Manufacturing",
        "headquarters_country": "India",
        "regions_hiring": ["India", "Middle East"],
        "official_careers_url": "https://www.larsentoubro.com/corporate/careers/",
        "ats_provider": "custom",
        "ats_board_token": None,
        "relevant_branches": ["Mechanical Engineering", "Civil Engineering", "Electrical Engineering", "Chemical Engineering", "Electronics and Communication"],
        "relevant_roles": ["Graduate Engineer Trainee (GET)", "Design Engineer", "Site Civil Engineer", "Electrical Systems Engineer"],
        "common_skills": ["AutoCAD", "SolidWorks", "ANSYS", "PLC", "MATLAB", "Project Management"],
        "description": "Leading Indian core engineering and EPC conglomerate recruiting mechanical, civil, electrical, and chemical engineering graduates.",
    },
    {
        "name": "Biocon",
        "slug": "biocon",
        "industry": "Biotechnology & Biopharmaceuticals",
        "headquarters_country": "India",
        "regions_hiring": ["India", "United States", "Malaysia"],
        "official_careers_url": "https://www.biocon.com/careers/",
        "ats_provider": "custom",
        "ats_board_token": None,
        "relevant_branches": ["Biotechnology", "Chemical Engineering"],
        "relevant_roles": ["Research Associate", "Bioprocess Engineer", "Quality Assurance Analyst", "Regulatory Affairs Trainee"],
        "common_skills": ["Bioprocessing", "Quality Control", "Data Analytics", "Python", "R", "Laboratory Validation"],
        "description": "Global biopharmaceutical enterprise headquartered in Bengaluru hiring biotechnology and chemical engineering talent.",
    },
]


def seed_companies_if_empty(db: Session) -> None:
    """Populate reference employer profiles without creating fake job vacancies."""
    if db.query(Company).count() > 0:
        return
    for item in CURATED_COMPANIES:
        db.add(Company(**item))
    db.commit()


def recommend_companies_for_profile(
    db: Session,
    profile: Optional[StudentProfile],
    branch_filter: Optional[str] = None,
    country_filter: Optional[str] = None,
) -> List[CompanyRecommendationResponse]:
    """Recommend relevant employers and attach any verified live openings stored in DB."""
    seed_companies_if_empty(db)
    companies = db.query(Company).all()

    user_branch = (branch_filter or (profile.branch if profile else "") or "").strip().lower()
    user_skills = {s.name.strip().lower() for s in (profile.skills or [])} if profile else set()
    pref_countries = []
    if country_filter:
        pref_countries = [country_filter.strip().lower()]
    elif profile:
        if profile.country:
            pref_countries.append(profile.country.strip().lower())
        prefs = profile.career_preferences or {}
        pref_countries.extend(str(c).strip().lower() for c in (prefs.get("preferred_countries") or []))

    all_active_jobs = (
        db.query(Job)
        .filter(Job.is_active == True)  # noqa: E712
        .order_by(Job.last_verified_at.desc())
        .limit(250)
        .all()
    )

    recommendations: List[CompanyRecommendationResponse] = []
    for comp in companies:
        score = 25.0
        reasons: List[str] = []

        comp_branches = [b.lower() for b in (comp.relevant_branches or [])]
        if user_branch and any(user_branch in b or b in user_branch for b in comp_branches):
            score += 35.0
            reasons.append(f"Regularly hires candidates from {profile.branch if profile and profile.branch else user_branch}.")

        comp_skills = [s.lower() for s in (comp.common_skills or [])]
        matched_skills = [s for s in (comp.common_skills or []) if s.lower() in user_skills]
        if matched_skills:
            score += min(25.0, len(matched_skills) * 6.0)
            reasons.append(f"Your skills overlap with common role requirements ({', '.join(matched_skills[:4])}).")

        comp_regions = [r.lower() for r in (comp.regions_hiring or [])]
        if pref_countries and any(any(pc in cr or cr in pc for cr in comp_regions) for pc in pref_countries):
            score += 15.0
            reasons.append("Operates hiring hubs in your preferred country/region.")

        # Attach ONLY genuine verified jobs from the Job table matching this company name
        company_needle = comp.name.split("(")[0].strip().lower()
        verified_jobs = [
            j for j in all_active_jobs if company_needle in (j.company_name or "").lower()
        ][:5]

        if not reasons:
            reasons.append(f"Relevant {comp.industry} employer for {comp.relevant_roles[0] if comp.relevant_roles else 'engineering'} roles.")

        recommendations.append(
            CompanyRecommendationResponse(
                id=comp.id,
                name=comp.name,
                slug=comp.slug,
                industry=comp.industry,
                headquarters_country=comp.headquarters_country,
                regions_hiring=comp.regions_hiring or [],
                official_careers_url=comp.official_careers_url,
                ats_provider=comp.ats_provider,
                ats_board_token=comp.ats_board_token,
                relevant_branches=comp.relevant_branches or [],
                relevant_roles=comp.relevant_roles or [],
                common_skills=comp.common_skills or [],
                description=comp.description,
                relevance_score=round(min(100.0, score), 1),
                relevance_reasons=reasons,
                verified_open_vacancies=verified_jobs,
            )
        )

    recommendations.sort(key=lambda r: (len(r.verified_open_vacancies), r.relevance_score), reverse=True)
    return recommendations
