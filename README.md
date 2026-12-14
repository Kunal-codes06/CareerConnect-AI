# CareerConnect AI — Find Your Career. Match Your Skills. Build Your Future.

A complete, deployable full-stack AI-powered global job discovery, transparent match scoring, resume diagnostics ("Why Am I Not Getting Shortlisted?"), skill roadmap, and application tracking platform.

## Key Features

- **Verified Job Discovery:** Aggregates real job and internship listings from **Remotive**, **Arbeitnow**, **Greenhouse** public boards, **Lever** public boards, and **Adzuna** (with API key) across India and global markets—never fabricating vacancies, salaries, or deadlines.
- **Student & Professional Profiles:** Supports 14+ educational branches (CSE, AIML, IT, ECE, EE, Mechanical, Civil, Chemical, Biotechnology, BCA, MCA, BBA, B.Com, Other), categorized skills, experience levels, and India/global work preferences.
- **Transparent Match & Eligibility Engine:** Scores roles 0–100 across Technical Skills (40%), Education (20%), Experience (15%), Role Relevance (15%), and Location (10%), while evaluating mandatory eligibility conditions separately.
- **AI Resume Analyzer & "Why Am I Not Getting Shortlisted?":** Parses PDF (PyMuPDF) and DOCX (`python-docx`) resumes privately, generates a Resume Quality Audit, performs A–J shortlist gap diagnostics with a requirement comparison table (`Matched`, `Partially Matched`, `Missing`, `Not Verifiable`), and exports improved `.docx`/`.txt` resumes only after user review and truthfulness confirmation.
- **Skill Gap & 7/30/60/90-Day Career Roadmap:** Prioritizes missing skills from real retrieved job descriptions and links to official learning resources.
- **Grounded AI Career Advisor:** Conversational assistant powered by Google Gemini API (with deterministic local fallback when `GEMINI_API_KEY` is omitted or external AI consent is disabled).
- **Application & Interview Tracker:** Bookmark jobs, log external submissions, track status transitions, and view real analytics charts.

## Tech Stack

- **Frontend:** React 18, Vite, Tailwind CSS, React Router, Axios, Lucide React, Recharts, Vitest + React Testing Library
- **Backend:** Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2, SQLite (dev) / PostgreSQL (prod), PyJWT, bcrypt, httpx, google-genai, PyMuPDF, python-docx, pytest

## Environment Variables Setup

1. **Backend (`backend/.env`):** Copy `backend/.env.example` to `backend/.env`:
   ```env
   SECRET_KEY=<generate-a-secure-random-hex-key>
   GEMINI_API_KEY=<optional-google-gemini-api-key>
   ADZUNA_APP_ID=<optional-adzuna-app-id>
   ADZUNA_APP_KEY=<optional-adzuna-app-key>
   ```
   > **Note:** The application remains fully functional even without `GEMINI_API_KEY` or `ADZUNA_*` keys (using Remotive, Arbeitnow, Greenhouse, Lever, and deterministic local analysis fallbacks).

2. **Frontend (`frontend/.env`):** Copy `frontend/.env.example` to `frontend/.env` (optional locally since Vite proxies `/api` or defaults to `http://localhost:8000/api/v1`):
   ```env
   VITE_API_BASE_URL=http://localhost:8000/api/v1
   ```

## Local Setup & Run Commands

### 1. Start Backend (FastAPI)

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Health check: `http://127.0.0.1:8000/health`
- Swagger API Docs: `http://127.0.0.1:8000/docs`

### 2. Start Frontend (React + Vite)

```powershell
cd frontend
npm run dev
```

- Open `http://localhost:5173`

## Running Tests

### Backend Tests (pytest)

```powershell
backend\.venv\Scripts\python.exe -m pytest tests/backend -v
```

### Frontend Tests (Vitest)

```powershell
cd frontend
npm test
```

## Documentation Index

- [Project Overview](docs/PROJECT_OVERVIEW.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [Deployment & GitHub Guide](docs/DEPLOYMENT_GUIDE.md)
- [Project Status](PROJECT_STATUS.md)
