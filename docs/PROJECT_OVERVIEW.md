# CareerConnect AI — Project Overview

**Tagline:** Find Your Career. Match Your Skills. Build Your Future.

CareerConnect AI is an intelligent global and India-focused job discovery, eligibility verification, resume diagnostic, and career roadmap platform built for college students, freshers, internship seekers, and experienced professionals across engineering, computer applications, business, and science branches.

## Core Design Principles

1. **Zero Fabricated Vacancies:** Job listings are retrieved strictly from external APIs (Adzuna, Remotive, Arbeitnow, Greenhouse, Lever). Missing salaries, deadlines, or locations are explicitly shown as `Not disclosed` / `Not specified` / `Unknown`.
2. **Transparent Match Math:** Match scores (0–100) display exact category scores and weights (`Technical Skills 40%`, `Education 20%`, `Experience 15%`, `Job Role Relevance 15%`, `Location Preference 10%`) alongside a clear disclaimer that match scores do not guarantee hiring or shortlisting.
3. **Fair Eligibility Checks:** Candidates are never automatically rejected based on academic branch unless a job posting explicitly marks a branch as mandatory. Missing profile/listing information yields `Insufficient Information` rather than guessing `Eligible`.
4. **Why Am I Not Getting Shortlisted?:** Compares uploaded PDF/DOCX resumes against real job descriptions across a requirement comparison table (`Matched`, `Partially Matched`, `Missing`, `Not Verifiable`) and A–J diagnostic sections without fabricating candidate credentials.
5. **Privacy & Consent-First AI:** Uploaded resumes are stored privately per user (`uploads/resumes/user_<id>/`), never exposed publicly, and sent to Google Gemini only when the user grants explicit AI consent. Every AI feature includes a working deterministic fallback if `GEMINI_API_KEY` is omitted.

## Architecture

```
React + Vite + Tailwind + Recharts (frontend/)
        │  HTTPS / Axios + JWT Bearer Auth
        ▼
FastAPI + Pydantic + Rate Limiter (backend/app/main.py)
   ├── API Routers (auth, profile, jobs, companies, resumes, skill_gap, applications, advisor, dashboard)
   ├── Modular AI Agents (job_discovery, eligibility, job_matching, resume_analysis, skill_gap, career_advisor)
   ├── External Adapters (adzuna, remotive, arbeitnow, greenhouse, lever)
   ├── Document Parsers (PyMuPDF PDF, python-docx DOCX)
   └── SQLAlchemy ORM (SQLite dev / PostgreSQL prod)
```
