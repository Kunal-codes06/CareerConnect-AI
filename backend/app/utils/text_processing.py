"""Text normalization, HTML stripping, skill extraction, and job hashing utilities."""

import hashlib
import re
from typing import List, Optional, Tuple
from bs4 import BeautifulSoup

# Curated canonical technical skills and keywords for transparent extraction
CANONICAL_SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "C", "Go", "Rust",
    "SQL", "R", "Kotlin", "Swift", "PHP", "Ruby", "Scala", "MATLAB",
    "React", "Next.js", "Angular", "Vue.js", "Node.js", "Express", "FastAPI",
    "Django", "Flask", "Spring Boot", "ASP.NET", "Tailwind CSS", "HTML", "CSS",
    "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite", "Oracle", "DynamoDB",
    "PyTorch", "TensorFlow", "Scikit-learn", "Keras", "Pandas", "NumPy",
    "Hugging Face", "LangChain", "OpenCV", "NLTK", "spaCy", "XGBoost",
    "Machine Learning", "Deep Learning", "NLP", "Computer Vision", "Generative AI",
    "LLM", "Data Science", "Data Analytics", "Power BI", "Tableau", "Excel",
    "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Terraform", "Jenkins",
    "Git", "GitHub", "Linux", "CI/CD", "REST API", "GraphQL", "Microservices",
    "Cybersecurity", "Network Security", "Penetration Testing", "SIEM",
    "AutoCAD", "SolidWorks", "ANSYS", "PLC", "Embedded Systems", "Verilog", "VHDL",
]

JOB_CATEGORIES = [
    ("AI and Machine Learning", ["machine learning", "ai ", "artificial intelligence", "deep learning", "llm", "nlp", "computer vision", "pytorch", "tensorflow", "ml engineer"]),
    ("Data Science", ["data scientist", "data science", "statistical modeling", "predictive analytics"]),
    ("Data Analytics", ["data analyst", "data analytics", "business intelligence", "power bi", "tableau", "sql analyst"]),
    ("Cybersecurity", ["cybersecurity", "security engineer", "soc analyst", "penetration", "infosec", "appsec"]),
    ("Cloud Computing", ["cloud engineer", "aws", "azure", "gcp", "cloud architect", "solutions architect"]),
    ("DevOps", ["devops", "sre", "site reliability", "kubernetes", "docker", "terraform", "ci/cd"]),
    ("Web Development", ["frontend", "full stack", "fullstack", "web developer", "react", "next.js", "vue", "angular"]),
    ("Software Development", ["software engineer", "software developer", "backend", "sde", "swe", "developer", "programmer"]),
    ("Business Analytics", ["business analyst", "product analyst", "operations analyst"]),
    ("Digital Marketing", ["digital marketing", "seo", "sem", "content marketing", "growth marketing"]),
    ("Mechanical Engineering", ["mechanical engineer", "cad", "solidworks", "ansys", "thermodynamics", "manufacturing"]),
    ("Electrical Engineering", ["electrical engineer", "power systems", "plc", "pcb", "embedded", "vlsi"]),
    ("Civil Engineering", ["civil engineer", "structural", "autocad", "construction", "geotechnical"]),
]


def strip_html(raw_html: str) -> str:
    """Convert HTML job descriptions into clean readable plain text."""
    if not raw_html:
        return ""
    soup = BeautifulSoup(raw_html, "html.parser")
    text = soup.get_text(separator="\n")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    cleaned = "\n".join(line for line in lines if line)
    return cleaned


def extract_skills_from_text(text: str, extra_tags: Optional[List[str]] = None) -> List[str]:
    """Extract explicitly mentioned canonical skills and tags from text."""
    if not text and not extra_tags:
        return []
    lower_text = f" {text.lower()} "
    found: List[str] = []
    seen = set()

    for skill in CANONICAL_SKILLS:
        s_lower = skill.lower()
        if len(s_lower) <= 2:
            pattern = rf"(?<![a-z0-9]){re.escape(s_lower)}(?![a-z0-9+#])"
            matched = re.search(pattern, lower_text) is not None
        else:
            pattern = rf"(?<![a-z0-9]){re.escape(s_lower)}(?![a-z0-9])"
            matched = re.search(pattern, lower_text) is not None
        if matched and s_lower not in seen:
            found.append(skill)
            seen.add(s_lower)

    if extra_tags:
        for tag in extra_tags:
            t_clean = str(tag).strip()
            if t_clean and t_clean.lower() not in seen and len(t_clean) <= 50:
                found.append(t_clean)
                seen.add(t_clean.lower())

    return found


def infer_category(title: str, description_plain: str, source_category: Optional[str] = None) -> str:
    """Categorize job into CareerConnect AI job categories based on explicit evidence."""
    combined = f"{title} {source_category or ''} {description_plain[:800]}".lower()
    for category, keywords in JOB_CATEGORIES:
        if any(kw in combined for kw in keywords):
            return category
    return "Other"


def infer_work_mode(
    title: str,
    location_raw: Optional[str],
    description_plain: str,
    remote_flag: Optional[bool] = None,
) -> str:
    """Determine work mode strictly from explicit job fields/text, else Unknown."""
    if remote_flag is True:
        return "Remote"
    combined = f"{title} {location_raw or ''} {description_plain[:600]}".lower()
    if re.search(r"\bhybrid\b", combined):
        return "Hybrid"
    if re.search(r"\bremote\b|\bwork from home\b|\bwfh\b|\bworldwide\b", combined):
        return "Remote"
    if re.search(r"\bonsite\b|\bon-site\b|\bin-office\b", combined):
        return "Onsite"
    if location_raw and location_raw.strip() and remote_flag is False:
        return "Onsite"
    return "Unknown"


def infer_employment_type(
    title: str, raw_type: Optional[str], description_plain: str
) -> str:
    """Determine employment type from explicit listing fields/title, else Unknown."""
    combined = f"{title} {raw_type or ''}".lower()
    if "intern" in combined:
        return "Internship"
    if "part_time" in combined or "part-time" in combined or "part time" in combined:
        return "Part-time"
    if "contract" in combined or "freelance" in combined:
        return "Contract"
    if "full_time" in combined or "full-time" in combined or "full time" in combined or "permanent" in combined:
        return "Full-time"
    if re.search(r"\binternship\b|\bintern\b", description_plain[:400].lower()):
        return "Internship"
    return "Unknown"


def extract_requirements_from_text(description_plain: str) -> Tuple[Optional[str], List[str], Optional[str]]:
    """Extract degree, branch, and experience requirements only if explicitly stated."""
    lower = description_plain.lower()

    degree_req = None
    degree_patterns = [
        r"(b\.?tech|b\.?e\.?|bachelor['s]?|b\.?sc|bca|mca|m\.?tech|m\.?sc|master['s]?|ph\.?d|mba)",
    ]
    deg_matches = re.findall(degree_patterns[0], lower)
    if deg_matches:
        unique_degs = []
        for m in deg_matches:
            norm = m.upper().replace(".", "")
            if norm not in unique_degs:
                unique_degs.append(norm)
        degree_req = ", ".join(unique_degs[:4])

    branch_reqs: List[str] = []
    branch_keywords = {
        "Computer Science": ["computer science", "cs/it", "cse"],
        "Information Technology": ["information technology", "cs/it"],
        "Artificial Intelligence / ML": ["artificial intelligence", "machine learning"],
        "Electronics and Communication": ["electronics", "ece"],
        "Electrical Engineering": ["electrical engineering", "eee"],
        "Mechanical Engineering": ["mechanical engineering"],
        "Civil Engineering": ["civil engineering"],
    }
    for branch_name, kws in branch_keywords.items():
        if any(kw in lower for kw in kws):
            branch_reqs.append(branch_name)

    exp_req = None
    exp_match = re.search(
        r"(\d+\s*[-–to]+\s*\d+\s*years?|\d+\+?\s*years?\s+of\s+experience|fresher|entry[- ]level|0[-–]1\s*years?)",
        lower,
    )
    if exp_match:
        exp_req = exp_match.group(0).strip()

    return degree_req, branch_reqs, exp_req


def compute_job_hash(title: str, company_name: str, original_url: str, location_raw: Optional[str]) -> str:
    """Compute a deterministic SHA-256 hash for cross-source job deduplication."""
    norm_title = re.sub(r"\s+", " ", (title or "").strip().lower())
    norm_company = re.sub(r"\s+", " ", (company_name or "").strip().lower())
    norm_loc = re.sub(r"\s+", " ", (location_raw or "").strip().lower())
    # Include URL path without tracking query strings if company+title could repeat across cities
    url_base = (original_url or "").split("?")[0].strip().lower()
    raw_key = f"{norm_company}|{norm_title}|{norm_loc}|{url_base}"
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()
