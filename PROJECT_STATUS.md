# CareerConnect AI — Project Status

Last Updated: 2026-12-12

## Completed Modules

- [x] Project directory structure (`frontend/`, `backend/`, `uploads/resumes/`, `docs/`, `tests/`)
- [x] Backend Core: Pydantic `Settings`, bcrypt password hashing, HS256 JWT auth, sliding-window rate limiter, CORS, safe global error handler
- [x] SQLAlchemy ORM Models & Database Init: `User`, `StudentProfile`, `Skill`, `Job`, `Company`, `SavedJob`, `Application`, `ResumeFile`, `ResumeAnalysis`, `SkillGapReport`, `ChatHistory`
- [x] External Job Integrations: Adzuna, Remotive (with 6h rate-limit cache), Arbeitnow, Greenhouse public boards, Lever public boards + SHA-256 deduplication
- [x] Modular AI Agents (Google Gemini `google-genai` structured JSON + deterministic fallback):
  - `job_discovery_agent.py`
  - `eligibility_agent.py`
  - `job_matching_agent.py` (40/20/15/15/10 weighted transparent scoring)
  - `resume_analysis_agent.py` (General Audit + "Why Am I Not Getting Shortlisted?" A–J report & comparison table)
  - `skill_gap_agent.py` (7/30/60/90-day roadmap + reliable official URLs)
  - `career_advisor_agent.py` (context-grounded conversational advisor)
- [x] Resume Upload Security & Export: PDF (PyMuPDF) & DOCX (`python-docx`) validation/extraction, per-user private directories, explicit AI consent tracking, user-reviewed & truthfulness-confirmed `.docx`/`.txt` export
- [x] Frontend SaaS UI (React + Vite + Tailwind CSS + Recharts + Lucide):
  - Landing Page (`/`) & Public Explore Jobs (`/explore-jobs`)
  - Auth (`/login`, `/register`) & Protected Sidebar Layout (`AppLayout`)
  - Dashboard, Find Jobs, Recommended Jobs, Companies, Resume Analyzer, Shortlist Analyzer, Skill Gap Analysis, Career Advisor, Application Tracker, My Profile, Settings
- [x] Documentation & Deployment Configs (`README.md`, `docs/*`, `frontend/vercel.json`, `render.yaml`)

## Pending / Optional Configuration (User Credentials)

- [ ] `GEMINI_API_KEY` in `backend/.env` — Enables Google Gemini AI structured responses (deterministic fallback currently active)
- [ ] `ADZUNA_APP_ID` and `ADZUNA_APP_KEY` in `backend/.env` — Enables Adzuna country-specific job search (Remotive, Arbeitnow, Greenhouse, Lever work without keys)
- [ ] Production PostgreSQL `DATABASE_URL` & Persistent Disk on Render + Vercel deployment

## Known Issues & Notes

- Recharts v2.15.x emits a standard npm deprecation notice suggesting v3 for future upgrades; charts render and build cleanly in Vite.
- Remotive public API requests are cached for 6 hours in-memory to comply with Remotive's rate-limit guidance (`<= 4 requests/day`, `<= 2 req/min`).

## Test Results

- **Backend (`pytest tests/backend -v`):** 10 passed, 0 failed (covers auth, JWT guards, profile CRUD, user isolation, Adzuna unconfigured handling, Remotive mock & failure resilience, job deduplication & filters, branch fairness & weighted scoring, PDF/DOCX validation/parsing, shortlist gap analysis, export gating, skill gap roadmap, advisor chat, application tracker).
- **Frontend (`npm test`):** 4 passed, 0 failed (`LandingPage`, `LoginPage`, `JobCard`, `StatusBadge`).
- **Frontend Production Build (`npm run build`):** Passed cleanly (`dist/` generated).

## How to Run Locally

1. Backend: `backend\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir backend`
2. Frontend: `cd frontend; npm run dev`
