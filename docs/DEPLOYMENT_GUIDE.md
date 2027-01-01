# Datapot Showcase — Cloud Deployment Guide

This guide documents the production-ready Free Tier cloud deployment of **Datapot Showcase** across **GitHub + Neon PostgreSQL + Render + Vercel**, including environment configuration, database migrations, durable upload handling, and troubleshooting.

---

## 1. Live Deployment Architecture & URLs

| Component | Service & Plan | Region | Live URL |
| :--- | :--- | :--- | :--- |
| **Source Code** | GitHub (Private Repository) | Global | https://github.com/phuongdd204680/datapot-showcase |
| **Frontend** | Vercel — Hobby (Free) | Edge / Global | https://datapot-showcase.vercel.app |
| **Backend API** | Render — Free Web Service | Singapore (`ap-southeast-1`) | https://datapot-showcase-api.onrender.com |
| **Swagger / OpenAPI** | Render — Free Web Service | Singapore | https://datapot-showcase-api.onrender.com/docs |
| **Health Check** | Render Liveness Probe | Singapore | https://datapot-showcase-api.onrender.com/api/v1/health |
| **DB Readiness** | Render + Neon Check | Singapore | https://datapot-showcase-api.onrender.com/api/v1/health/db |
| **Database** | Neon PostgreSQL (Free Tier) | AWS Singapore (`ap-southeast-1`) | Managed PostgreSQL (configured via Render secret `DATABASE_URL`) |

```mermaid
flowchart LR
    U["Public User / Evaluator"] --> V["Vercel Hobby<br/>datapot-showcase.vercel.app"]
    V -->|"HTTPS REST + CORS"| R["Render Free Web Service<br/>datapot-showcase-api.onrender.com"]
    R -->|"SQLAlchemy 2.0 + psycopg3 (TLS)"| N[("Neon PostgreSQL Free<br/>AWS Singapore")]
```

---

## 2. Deployment Workflow (Step-by-Step)

### Step 1 — GitHub Repository
- Branch: `main`
- Visibility: Private (`https://github.com/phuongdd204680/datapot-showcase`)
- `.gitignore` excludes `.env`, `.env.*`, `node_modules/`, `.next/`, `.venv/`, `__pycache__/`, and local runtime uploads.
- No secrets, credentials, or `.env` files are committed to version control.

### Step 2 — Neon PostgreSQL (Free Tier)
1. Create a Free Tier project named `datapot-showcase` in Neon Console (`https://console.neon.tech`), region **AWS Asia Pacific 1 (Singapore)**.
2. Copy the direct PostgreSQL connection string (`sslmode=require&channel_binding=require`).
3. Format for SQLAlchemy + `psycopg` v3:
   ```text
   postgresql+psycopg://<db_user>:<db_password>@<neon_host>/<db_name>?sslmode=require&channel_binding=require
   ```
   *(Note: `backend/app/core/database.py` and `backend/alembic/env.py` also auto-normalize `postgres://` and `postgresql://` schemes to `postgresql+psycopg://`.)*

### Step 3 — Running Database Migrations & Seeding
Migrations are executed automatically on every Render startup, and can also be run manually from a local machine against Neon using a process-scoped environment variable (never committed to `.env` in Git):

```powershell
cd backend
$env:DATABASE_URL = "postgresql+psycopg://<db_user>:<db_password>@<neon_host>/<db_name>?sslmode=require&channel_binding=require"

# Apply all Alembic migrations (0001_initial_schema, 0002_stored_images)
.\.venv\Scripts\alembic.exe upgrade head

# Run idempotent baseline seeder (courses, demo personas, sample PNGs, curated projects)
.\.venv\Scripts\python.exe -m app.seed.seed_data

# Optional: reset demo database back to pristine curated state
.\.venv\Scripts\python.exe -m app.seed.seed_data --reset
```

### Step 4 — Backend on Render (Free Web Service)
Create a Web Service connected to `phuongdd204680/datapot-showcase` with:

- **Name:** `datapot-showcase-api`
- **Runtime / Language:** `Python 3`
- **Branch:** `main`
- **Region:** `Singapore (Southeast Asia)`
- **Root Directory:** `backend`
- **Build Command:**
  ```bash
  pip install -r requirements.txt
  ```
- **Start Command:**
  ```bash
  alembic upgrade head && python -m app.seed.seed_data && uvicorn app.main:app --host 0.0.0.0 --port $PORT
  ```
- **Instance Type:** `Free` ($0/month)
- **Health Check Path:** `/api/v1/health`

#### Render Environment Variables

| Key | Value (Example / Placeholder) | Notes |
| :--- | :--- | :--- |
| `PYTHON_VERSION` | `3.12.8` | Pins Python runtime to match tested dependencies |
| `DATABASE_URL` | `postgresql+psycopg://<user>:<password>@<host>/<db>?sslmode=require&channel_binding=require` | Secret — set only in Render Dashboard |
| `APP_ENV` | `demo` | **Important:** Must NOT be `production` while `DEMO_AUTH_ENABLED=true` |
| `DEMO_AUTH_ENABLED` | `true` | Enables Demo Persona switcher for public evaluation |
| `LOG_LEVEL` | `INFO` | Structured JSON request logs |
| `STORAGE_DIR` | `./storage` | Local ephemeral cache directory |
| `MAX_UPLOAD_SIZE_MB` | `5` | Maximum raster image upload size |
| `CORS_ORIGINS` | `https://datapot-showcase.vercel.app,http://localhost:3000` | Comma-separated allowed frontend origins |

### Step 5 — Frontend on Vercel (Hobby Free)
Import `phuongdd204680/datapot-showcase` into Vercel with:

- **Project Name:** `datapot-showcase`
- **Root Directory:** `frontend`
- **Framework Preset:** `Next.js`
- **Build Command:** `next build` (default)
- **Plan:** `Hobby` ($0/month)

#### Vercel Environment Variables

| Key | Value |
| :--- | :--- |
| `NEXT_PUBLIC_API_URL` | `https://datapot-showcase-api.onrender.com/api/v1` |
| `NEXT_PUBLIC_API_BASE_URL` | `https://datapot-showcase-api.onrender.com/api/v1` |
| `INTERNAL_API_URL` | `https://datapot-showcase-api.onrender.com/api/v1` |
| `NEXT_PUBLIC_DEFAULT_PERSONA` | `public-visitor` |

---

## 3. Ephemeral Filesystem & Upload Durability

Render Free Web Services use an **ephemeral filesystem** that resets on redeploy or idle spin-down. To prevent uploaded screenshots from returning `404` after a restart without paying for external object storage:

1. **Sample Images (`sample_*.png`):** Generated automatically on startup by `app.seed.sample_images.ensure_sample_images` and also lazily regenerated on demand if missing.
2. **User-Uploaded Images:** On upload (`POST /api/v1/projects/{id}/images`), the validated, EXIF-stripped PNG bytes are written to `./storage/uploads` **and** persisted into the `stored_images` table in Neon PostgreSQL (migration `0002_stored_images`).
3. **Automatic Rehydration:** When `GET /api/v1/files/{filename}` does not find an uploaded file on local disk, it checks authorization, retrieves the image bytes from `stored_images` in Neon, rehydrates the local cache, and serves the image seamlessly.

---

## 4. Demo Accounts (Persona Switcher)

| Persona Key | Role | Display Name | Cohort |
| :--- | :--- | :--- | :--- |
| `public-visitor` | `PUBLIC` | Public Visitor | Unauthenticated gallery visitor |
| `student-open-01` | `STUDENT` | Nguyễn Minh Anh | Open Cohort (`PBI-K42`) |
| `student-corp-01` | `STUDENT` | Trần Hoàng Nam | Corporate Cohort (`FAB-DN-08`) |
| `admin-mod-01` | `ADMIN` | Lê Thu Hà | Datapot Product & Academic Moderator |

---

## 5. Troubleshooting

| Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| First page load takes 30–50s | Render Free Web Service cold-starting after 15 min idle | Wait for the initial request to wake Render; subsequent requests are fast. Hit `/api/v1/health` to pre-warm before a live demo. |
| Backend crashes on startup with `DEMO_AUTH_ENABLED cannot be true when APP_ENV is set to 'production'` | Safety kill-switch in `backend/app/core/config.py` | Set `APP_ENV=demo` on Render when running the public demo with Demo Personas enabled. |
| Browser shows CORS error calling Render API | `CORS_ORIGINS` missing the exact Vercel origin | Update `CORS_ORIGINS` on Render to include `https://datapot-showcase.vercel.app` (no trailing slash) and redeploy. |
| `ModuleNotFoundError: No module named 'psycopg2'` | SQLAlchemy URL uses `postgresql://` without `+psycopg` | Ensure `DATABASE_URL` uses `postgresql+psycopg://` (auto-normalized in `database.py` and `alembic/env.py`). |
| Database connection drops after idle period | Neon serverless compute suspends after inactivity | `pool_pre_ping=True` and `pool_recycle=300` are enabled in `backend/app/core/database.py` to auto-reconnect cleanly. |
