# CareerConnect AI — API Documentation

Base URL (Local): `http://localhost:8000/api/v1`  
Interactive Swagger Docs: `http://localhost:8000/docs`  
Health Check: `GET /health`

All private endpoints require header: `Authorization: Bearer <access_token>`.

## 1. Authentication (`/api/v1/auth`)
- `POST /register` — Register user (`full_name`, `email`, `password`) and auto-initialize `StudentProfile`. Returns JWT `access_token` and `user`.
- `POST /login` — Authenticate with `email` and `password`. Returns JWT `access_token`.
- `GET /me` — Get authenticated user details.
- `PUT /consent` — Update `ai_processing_consent` (`true`/`false`) with timestamp.
- `POST /change-password` — Update password after verifying `current_password`.

## 2. Student Profile (`/api/v1/profile`)
- `GET /metadata` — Returns supported branches (14 options), skill categories, experience levels, and work modes.
- `GET /` — Retrieve authenticated user's profile and completion percentage.
- `PUT /` — Update personal, academic, experience, skills, and career preference fields.

## 3. Jobs & Matching (`/api/v1/jobs`)
- `GET /sources-status` — Configuration readiness for Adzuna, Remotive, Arbeitnow, Greenhouse, and Lever.
- `GET /` — Search and filter cached verified jobs (`query`, `country`, `city`, `work_mode`, `employment_type`, `category`, `source_name`, `limit`).
- `POST /discover` — Fetch fresh vacancies concurrently from selected/configured external APIs, deduplicate by SHA-256 `source_job_hash`, and store in DB.
- `GET /recommended` — Return ranked `RecommendedJobResponse` objects with 40/20/15/15/10 category breakdown and separate eligibility evaluation.
- `GET /{job_id}` — Fetch single job detail.
- `POST /{job_id}/eligibility` — Evaluate user's eligibility (`Eligible`, `Potentially Eligible`, `Not Eligible`, `Insufficient Information`).

## 4. Companies (`/api/v1/companies`)
- `GET /recommendations` — Branch/skill/region-aligned company recommendations with official careers URLs and any matching verified open vacancies from `jobs`.

## 5. Resumes & "Why Am I Not Getting Shortlisted?" (`/api/v1/resumes`)
- `POST /upload` — Multipart upload (`.pdf` or `.docx`, max 5 MB, magic-byte validated). Extracts text safely via PyMuPDF / python-docx.
- `GET /` — List authenticated user's uploaded resumes.
- `GET /{resume_id}/text` — Retrieve extracted text for user review/editing.
- `DELETE /{resume_id}` — Delete resume file and DB record (owner-only).
- `POST /analyze` — Run general resume quality audit.
- `POST /shortlist-analysis` — Run A–J "Why Am I Not Getting Shortlisted?" analysis + requirement comparison table against a selected `job_id` or pasted real job description.
- `GET /analyses` — List past resume & shortlist reports.
- `POST /export-approved` — Generate downloadable `.docx` or `.txt` resume ONLY when `user_confirmed_truthfulness=true`.

## 6. Skill Gap & Roadmaps (`/api/v1/skill-gap`)
- `POST /analyze` — Analyze skills against retrieved jobs for `target_role`; generates 7/30/60/90-day roadmaps, project ideas, and reliable learning URLs.
- `GET /reports` — List past skill gap reports.

## 7. Application Tracker (`/api/v1/applications`)
- `GET /saved`, `POST /saved`, `DELETE /saved/{saved_id}` — Manage bookmarked jobs.
- `GET /`, `POST /`, `PATCH /{id}`, `DELETE /{id}` — Manage tracked applications (`Saved`, `Applied`, `Interview Scheduled`, `Assessment Pending`, `Selected`, `Rejected`, `Withdrawn`).
- `GET /analytics` — Real counts of total, active, interviews, offers, and rejections.

## 8. AI Career Advisor (`/api/v1/advisor`)
- `POST /chat` — Context-aware career guidance grounded in user profile, verified jobs, company directory, authorized resume audit, and chat history.
- `GET /history`, `DELETE /history` — Read or clear session conversation history.

## 9. Dashboard (`/api/v1/dashboard`)
- `GET /` — Aggregated real dashboard statistics, completion percentage, top recommendations, interviews, deadlines, skill gap summary, and API status.
