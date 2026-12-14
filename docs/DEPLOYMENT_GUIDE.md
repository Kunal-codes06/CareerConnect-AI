# CareerConnect AI — Deployment & GitHub Setup Guide

## 1. GitHub Repository Setup

```bash
git init
git add .
git commit -m "Initial CareerConnect AI full-stack platform"
git branch -M main
git remote add origin https://github.com/<your-username>/careerconnect-ai.git
git push -u origin main
```

> Confirm `.env`, `*.db`, and `uploads/resumes/*` are ignored via `.gitignore` before pushing.

## 2. Backend Deployment (Render)

1. Provision a **PostgreSQL** database on Render (persistent storage — never use ephemeral SQLite in production).
2. Create a **Web Service** on Render pointing to the `backend/` root directory (or use `render.yaml` included at the project root).
   - **Build Command:** `pip install -r requirements.txt && pip install psycopg[binary]`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/health`
3. Attach a **Persistent Disk** mounted at `/var/data/uploads/resumes` (or integrate private S3/R2 object storage) and set `UPLOAD_DIR=/var/data/uploads/resumes` so uploaded resumes survive container restarts.
4. Set Environment Variables in Render:
   - `ENVIRONMENT=production`
   - `DEBUG=false`
   - `SECRET_KEY=<generate-64-char-random-hex>`
   - `DATABASE_URL=<Render Internal/External PostgreSQL URI with postgresql+psycopg://>`
   - `CORS_ORIGINS=https://<your-vercel-domain>.vercel.app`
   - `GEMINI_API_KEY=<your-google-gemini-key>` (optional; local fallback remains active if omitted)
   - `ADZUNA_APP_ID=<your-adzuna-app-id>` (optional)
   - `ADZUNA_APP_KEY=<your-adzuna-app-key>` (optional)

## 3. Frontend Deployment (Vercel)

1. Import the repository into **Vercel** and set **Root Directory** to `frontend`.
2. Framework Preset: **Vite** (`npm run build`, output directory `dist`).
3. `frontend/vercel.json` is already configured with SPA rewrites so React Router paths (`/dashboard`, `/resume-analyzer`, etc.) load directly on refresh.
4. Add Environment Variable in Vercel:
   - `VITE_API_BASE_URL=https://<your-render-backend>.onrender.com/api/v1`
5. Deploy and verify HTTPS CORS communication with `https://<your-render-backend>.onrender.com/health`.
