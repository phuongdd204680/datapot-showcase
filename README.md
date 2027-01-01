# Datapot Showcase — Góc sản phẩm học viên

Prototype for the Datapot **Frontier AI Deployment Engineer** assessment. It helps Datapot learners (Power BI, Microsoft Fabric, AI & Copilot, Data Analytics) turn a few lines of notes and a screenshot into a publishable case study — with **privacy masking, explicit student consent, and admin moderation** before anything appears in a public gallery.

> [!IMPORTANT]
> **Simulated AI & synthetic data.** This prototype does **not** call any real AI/LLM service. All "AI" output (titles, case-study draft, social caption, privacy detection, masking, quality score) comes from a **deterministic rule- and template-based Python engine** (`engine: "rule-based"`, `version: "1.0"`, every response flagged `"simulation": true`). All courses, people, companies, projects and screenshots are **synthetic**. No API keys are needed.

- One-page solution proposal (Vietnamese): [deliverables/Datapot_Solution_Proposal.pdf](deliverables/Datapot_Solution_Proposal.pdf)
- Demo script (3–5 min): [deliverables/DEMO_SCRIPT.md](deliverables/DEMO_SCRIPT.md)
- Cloud deployment guide: [docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)

## Live Cloud Demo (Free Tier)

| Component | Platform | URL / Status |
| :--- | :--- | :--- |
| **Frontend (Web App)** | Vercel (Hobby Free) | https://datapot-showcase.vercel.app |
| **Backend (FastAPI)** | Render (Free Web Service, Singapore) | https://datapot-showcase-api.onrender.com |
| **API Docs (Swagger)** | Render | https://datapot-showcase-api.onrender.com/docs |
| **Health / DB Check** | Render + Neon | https://datapot-showcase-api.onrender.com/api/v1/health/db |
| **Database** | Neon PostgreSQL (Free Tier, Singapore) | Managed PostgreSQL (Alembic migrated + seeded) |
| **Source Repository** | GitHub (Private) | https://github.com/phuongdd204680/datapot-showcase |

> [!NOTE]
> Render Free Web Services spin down after 15 minutes of inactivity. The first request after an idle period may take ~30–50 seconds to cold-start before returning normally.

---

## 1. Product Overview

| Module | Who | What it does |
| :--- | :--- | :--- |
| **Student Portal** (`/student`) | Learner | Guided intake form (3 short notes + tags + up to 3 PNG/JPG/WEBP screenshots, in-browser redaction tool) → simulated AI draft → edit → privacy sidebar with one-click **Mask All Sensitive Data** → 3-checkbox consent bound to a SHA-256 content hash → submit for review. |
| **Simulated AI Engine** (`backend/app/simulator/`) | System | 3 title candidates, 4-section case study, social caption, regex/dictionary privacy scan (email, phone, IDs, company names, financial figures, secrets), placeholder masking, 0–100 quality score with suggestions. |
| **Admin Dashboard** (`/admin`) | Datapot moderator | KPIs, moderation queue, inspector (content, privacy audit, consent receipt), approve / request revision / reject, publish (with Featured Highlight), unpublish/restore, global moderation history. Admins cannot edit student prose. |
| **Public Gallery** (`/`, `/showcase/[slug]`) | Anyone | Search/filter **only `PUBLISHED`** projects, featured highlights, detail page. Raw notes and (for anonymised corporate projects) employer names are never exposed. |
| **Rewards** | Learner | +100 points and a course badge recorded once on first publication. |

Workflow states: `DRAFT → AI_GENERATED → PENDING_REVIEW → APPROVED → PUBLISHED`, plus `REVISION_REQUESTED`, `REJECTED` (terminal), `UNPUBLISHED`. See [docs/STATE_MACHINE.md](docs/STATE_MACHINE.md).

---

## 2. Architecture

```mermaid
flowchart LR
    B["Browser + Demo Persona Switcher"] -->|"REST + X-Demo-Persona"| FE["frontend: Next.js 14 (:3000)"]
    FE -->|"JSON / multipart"| BE["backend: FastAPI (:8000)"]
    BE --> SIM["Simulated AI Engine (in-process, offline)"]
    BE --> DB[("PostgreSQL 16 (:5432), 9 tables")]
    BE --> FS[("Volume /app/storage: images")]
```

Modular monolith: thin FastAPI routers → domain services (submission, moderation, gallery, stats, storage) → formal state machine → SQLAlchemy 2.0. Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/DATABASE_DESIGN.md](docs/DATABASE_DESIGN.md), [docs/API_DESIGN.md](docs/API_DESIGN.md).

## 3. Technology Stack

| Layer | Technology |
| :--- | :--- |
| Frontend | Next.js 14 (App Router), TypeScript (strict), Tailwind CSS, Radix UI / shadcn/ui, React Hook Form + Zod, HTML5 Canvas redaction |
| Backend | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, Pillow |
| Database | PostgreSQL 16 (`postgres:16-alpine`); tests use SQLite |
| AI | Deterministic rule/template simulator (no external AI) |
| Tooling | Docker Compose, pytest, ruff, ESLint |

---

## 4. Prerequisites

- **Docker path (recommended):** Docker Desktop (or Docker Engine) with Compose v2.
- **Manual path:** Python 3.12, Node.js 20 LTS + npm, and a PostgreSQL 16 database.
- Free ports: `3000`, `8000`, `5432`.

## 5. Environment Setup

```powershell
Copy-Item .env.example .env      # macOS/Linux: cp .env.example .env
```

| Variable | Default in `.env.example` | Purpose |
| :--- | :--- | :--- |
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | `datapot` / local dev value / `datapot_showcase` | Local Docker PostgreSQL container |
| `DATABASE_URL` | `postgresql+psycopg://...@db:5432/datapot_showcase` | Backend DB connection (use `localhost` instead of `db` when running the backend outside Docker) |
| `APP_ENV` | `development` | `production` refuses demo auth |
| `DEMO_AUTH_ENABLED` | `true` | Enables the demo persona header |
| `STORAGE_DIR` | `./storage` (Compose overrides to `/app/storage`) | Image storage |
| `MAX_UPLOAD_SIZE_MB` | `5` | Upload limit |
| `CORS_ORIGINS` | `http://localhost:3000` | Allowed frontend origin |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000/api/v1` | Browser → API |
| `INTERNAL_API_URL` | `http://backend:8000/api/v1` | Next.js server → API inside Docker |
| `NEXT_PUBLIC_DEFAULT_PERSONA` | `public-visitor` | Initial persona |

`.env` is git-ignored. The sample password only protects the throwaway local container — change it for any shared environment. No AI/API keys exist or are required.

## 6. Installation & Startup

### Option A — Docker Compose

```powershell
docker compose up --build
```

The backend entrypoint runs `alembic upgrade head`, then the idempotent synthetic seeder, then Uvicorn.

| URL | What |
| :--- | :--- |
| http://localhost:3000 | App (public gallery, persona switcher) |
| http://localhost:8000/docs | OpenAPI / Swagger UI |
| http://localhost:8000/api/v1/health | Health check |
| http://localhost:8000/api/v1/health/db | DB connectivity |

```powershell
docker compose exec backend python -m app.seed.seed_data --reset   # restore pristine demo data
docker compose down        # stop (add -v to delete volumes)
```

> [!WARNING]
> The Compose configuration has been reviewed statically but **was not executed on the development machine** (Docker not installed there). See [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md). If it fails on your host, use Option B.

### Option B — Manual (Windows PowerShell)

```powershell
# Backend (PostgreSQL 16 running; set DATABASE_URL in .env to use localhost)
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
python -m app.seed.seed_data
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev        # http://localhost:3000
```

---

## 7. Demo Accounts (Personas)

There are **no usernames or passwords**. Pick a persona from the **"Demo Persona"** switcher in the top navbar; the frontend sends it as the `X-Demo-Persona` header and the backend enforces role and ownership checks.

| Persona key | Role | Display name | Use for |
| :--- | :---: | :--- | :--- |
| `public-visitor` | PUBLIC | Public Visitor | Browse the public gallery |
| `student-open-01` | STUDENT | Nguyễn Minh Anh (Open cohort · PBI-K42) | Open-class learner flow |
| `student-corp-01` | STUDENT | Trần Hoàng Nam (Corporate cohort · FAB-DN-08) | Corporate learner, sensitive-data masking, anonymised attribution |
| `admin-mod-01` | ADMIN | Lê Thu Hà (Moderator) | Review, approve, publish |

Demo auth is a prototype convenience only and is blocked when `APP_ENV=production`.

## 8. Seeded Synthetic Data

4 courses · 5 synthetic learners (2 switchable + 3 alumni) · 4 generated dashboard PNGs · 6 demo projects: 3 `PUBLISHED` (2 highlighted), 1 `PENDING_REVIEW`, 1 `REVISION_REQUESTED`, 1 `AI_GENERATED` containing synthetic PII for the masking demo. Seeding runs only when no project exists; `--reset` restores it.

## 9. Demo Scenarios

1. **Happy path (corporate learner):** Persona *Trần Hoàng Nam* → `/student/new` → fill notes (or **Fill Synthetic Demo Notes**) → **Generate Showcase Draft with Simulated AI** → processing screen → **View AI Simulation Results** → **Open Content Editor & Approve** → **Mask All Sensitive Data** → tick 3 consent boxes → **Approve Content & Submit for Moderation** → status `PENDING_REVIEW`.
2. **Moderation:** Persona *Lê Thu Hà* → `/admin/queue` → open the submission → review privacy audit & consent receipt → **Approve & Publish...** (optionally **Featured Highlight**).
3. **Public gallery:** Persona *Public Visitor* → `/` → new card appears → open detail page; no raw notes, emails, phones or keys.
4. **Revision loop:** Admin **Request Revision...** → student edits and re-consents (Consent v2) → admin approves.
5. **Rejection:** Admin **Reject Submission...** with reason → terminal, cannot be published, 0 points.
6. **Authorization:** a student cannot see other students' drafts or call admin endpoints (`403`); unpublished projects return `404` in the gallery.

Full narrated script: [deliverables/DEMO_SCRIPT.md](deliverables/DEMO_SCRIPT.md).

## 10. Verification

```powershell
# backend/ (venv active)
pytest ../tests -q            # 74 tests (59 unit + 15 integration), SQLite
ruff check app ../tests
alembic upgrade head --sql    # offline PostgreSQL DDL
# frontend/
npm run typecheck; npm run lint; npm run build
```

Latest results: [docs/E2E_TEST_REPORT.md](docs/E2E_TEST_REPORT.md). Strategy: [docs/TEST_STRATEGY.md](docs/TEST_STRATEGY.md). Limitations: [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md).

## 11. Project Structure

```text
datapot-showcase/
├── docker-compose.yml          # db + backend + frontend
├── .env.example                # environment template (copy to .env)
├── assessment/                 # original assessment brief (PDF)
├── deliverables/
│   ├── Datapot_Solution_Proposal.pdf
│   └── DEMO_SCRIPT.md
├── backend/
│   ├── Dockerfile, entrypoint.sh, requirements.txt, alembic.ini
│   ├── alembic/versions/0001_initial_schema.py
│   └── app/
│       ├── main.py             # FastAPI app factory, middleware, error handlers
│       ├── api/v1/             # routers: health, auth, projects, files, submissions, admin, gallery, stats
│       ├── core/               # config, database, enums, errors, logging, security (personas/RBAC)
│       ├── models/             # 9 SQLAlchemy models
│       ├── schemas/            # Pydantic DTOs
│       ├── services/           # state machine, submission, moderation, gallery, stats, storage, hashing
│       ├── repositories/
│       ├── simulator/          # rule-based simulated AI engine
│       └── seed/               # synthetic seed data + sample image generator
├── frontend/
│   ├── Dockerfile, package.json, next.config.mjs
│   └── src/
│       ├── app/                # routes: /, /showcase/[slug], /student/**, /admin/**
│       ├── components/         # ui, shared, student, admin, showcase
│       ├── context/            # persona & toast contexts
│       └── lib/                # api client, types, constants
├── tests/
│   ├── unit/                   # simulator, scanner, masker, scorer, state machine, storage, errors
│   └── integration/            # end-to-end API scenarios, governance, regressions
└── docs/                       # architecture, database, API, tests, limitations, and design docs
```
