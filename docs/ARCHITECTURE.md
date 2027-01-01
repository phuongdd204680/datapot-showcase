# Solution Architecture — Datapot Showcase

- **Document ID:** `ARCH-DATAPOT-SHOWCASE-03`
- **Author Role:** Senior Solution Architect & Backend Architect
- **Upstream References:** `docs/BUSINESS_ANALYSIS.md`, `docs/PRD.md`, `docs/USER_FLOWS.md`, `docs/USER_STORIES.md`, `docs/ACCEPTANCE_CRITERIA.md`
- **Companion Architecture Docs:** `docs/DATABASE_DESIGN.md`, `docs/API_DESIGN.md`, `docs/SECURITY_DESIGN.md`, `docs/STATE_MACHINE.md`

---

## 1. Architectural Overview & Prototype Fit

**Datapot Showcase** adopts a **Modular Monolith** backend paired with a **Modern Component-Driven Web Frontend** and a **Single Relational Database**, orchestrated locally through **Docker Compose**.

### Architecture Pattern Summary
- **Architecture Pattern:** Three-tier containerized application (Next.js Web App + FastAPI Modular Monolith + PostgreSQL 16).
- **Communication Pattern:** Synchronous JSON REST API (`/api/v1/*`) + multipart image upload (`multipart/form-data`).
- **AI Execution Pattern:** In-process deterministic Python Rule & Template Simulator (`engine: "rule-based"`, `version: "1.0"`). **No external LLM/AI API is called** — all "AI" output in this prototype is simulated and works fully offline.
- **Persistence Pattern:** Normalized relational schema in PostgreSQL using Neon-compatible SQL features (`gen_random_uuid()`, `TIMESTAMPTZ`, `JSONB`, standard `CHECK` constraints) + local volume file storage for static sanitized screenshots.
- **Authentication Pattern:** Header-driven **Demo Persona Switcher** (`X-Demo-Persona`) resolved by FastAPI dependencies—eliminating login friction during live technical interviews while enforcing strict server-side role and ownership guards.

### Why This Architecture Is Ideal for a Technical Assessment Prototype
1. **Zero External Failure Modes During Live Demo:** No cloud API keys, OAuth callbacks, webhook tunnels, message brokers, or external LLM rate limits can fail mid-interview. One command (`docker compose up --build`) boots a deterministic, self-seeded system.
2. **Right-Sized Complexity (No Over-Engineering):** Avoids microservices, Redis caches, Celery workers, and S3 emulators; synchronous in-process Python execution and a single PostgreSQL instance are sufficient for the *assumed* prototype scale (`40–70 submissions/month`, `< 1,000` showcase items — planning assumptions, not load-tested figures).
3. **Clear Separation of Concerns:** Even within a single FastAPI service, domain boundaries (`projects`, `submissions`, `simulator`, `moderation`, `gallery`, `storage`) sit in isolated modules with clean service interfaces—demonstrating production-grade engineering discipline without infrastructure sprawl.
4. **Path to Production (future work, not implemented):** The schema uses Neon-compatible PostgreSQL features and the simulator (`app/simulator/engine.py`) and file storage (`StorageService`) sit behind Python service boundaries. A production version would need to add a real LLM adapter (e.g., Azure OpenAI), object storage, and real identity (e.g., Entra ID) — none of these integrations exist in the prototype.

---

## 2. High-Level System Architecture Diagram

```mermaid
flowchart TB
    subgraph Client["Browser Client (Presenter / Evaluator)"]
        UI_Switcher["Top-Bar Demo Persona Switcher"]
        UI_Student["Module A: Student Portal + Canvas Blur Tool"]
        UI_Admin["Module C: Admin Moderation & Analytics"]
        UI_Public["Module D: Public Showcase Gallery"]
    end

    subgraph Docker["Docker Compose Local Network (datapot-net)"]
        subgraph Frontend["frontend: Next.js + TypeScript + Tailwind + shadcn/ui (:3000)"]
            NextApp["App Router Pages & Client Workspaces"]
            APIClient["Typed REST Client (attaches X-Demo-Persona)"]
        end

        subgraph Backend["backend: Python + FastAPI + Pydantic + SQLAlchemy (:8000)"]
            Routers["REST API Routers (/api/v1/*)"]
            AuthDep["Demo Persona & RBAC Guard Dependency"]
            DomainSvc["Submission, Consent, Moderation & Publication Services"]
            StateGuard["Formal Submission State Machine Guard"]

            subgraph SimEngine["Module B: Deterministic Simulated AI Engine (Offline Python)"]
                TitleSim["Title Generator"]
                StorySim["Template Case-Study & Social Writer"]
                PrivScan["Regex + Dictionary Privacy Scanner"]
                Masker["Context-Preserving Token Masker"]
                Scorer["0-100 Rubric Scorer & Coach"]
            end

            FileSvc["Image Validator & Local File Service"]
        end

        subgraph DataLayer["Persistence & Local Storage"]
            PG[("postgres: PostgreSQL 16 (:5432)\nNeon-Compatible Schema")]
            FS[("Local Volume: /app/storage\nSanitized PNG/JPG/WEBP + Seed Samples")]
        end
    end

    UI_Switcher --> NextApp
    UI_Student --> NextApp
    UI_Admin --> NextApp
    UI_Public --> NextApp
    NextApp --> APIClient
    APIClient -->|"JSON REST & Multipart HTTP"| Routers
    Routers --> AuthDep
    AuthDep --> DomainSvc
    DomainSvc --> StateGuard
    DomainSvc --> SimEngine
    DomainSvc --> FileSvc
    DomainSvc -->|"SQLAlchemy 2.0 ORM"| PG
    FileSvc -->|"Read / Write Raster Images"| FS
```

---

## 3. Component Architecture Breakdown

### 3.1 Frontend Architecture (`frontend/`)
Built with **Next.js (App Router)**, **TypeScript**, **Tailwind CSS**, and **`shadcn/ui`**.

- **Directory Structure:**
  ```text
  frontend/
  ├── src/
  │   ├── app/
  │   │   ├── layout.tsx                 # Global shell + GlobalNavbar + Demo Persona Switcher
  │   │   ├── page.tsx                   # Public Showcase ("Góc sản phẩm học viên") landing
  │   │   ├── not-found.tsx              # Branded 404
  │   │   ├── showcase/[slug]/page.tsx   # Public project detail page
  │   │   ├── student/
  │   │   │   ├── page.tsx               # Student dashboard & submission history
  │   │   │   ├── new/page.tsx           # Guided project intake form
  │   │   │   └── submissions/[id]/
  │   │   │       ├── page.tsx           # Submission detail / status
  │   │   │       ├── intake/page.tsx    # Edit raw intake notes
  │   │   │       ├── processing/page.tsx# 4-step simulated AI processing screen
  │   │   │       ├── results/page.tsx   # Generated content results
  │   │   │       └── edit/page.tsx      # Editor + privacy sidebar + masking + consent
  │   │   └── admin/
  │   │       ├── page.tsx               # Admin overview & KPIs
  │   │       ├── queue/page.tsx         # Moderation queue
  │   │       ├── history/page.tsx       # Global moderation history
  │   │       └── submissions/[id]/page.tsx # Moderation inspector (content, privacy audit, consent, actions)
  │   ├── components/
  │   │   ├── ui/                        # shadcn/ui primitives (Button, Card, Badge, Tabs, Dialog...)
  │   │   ├── shared/                    # GlobalNavbar, PersonaSwitcher, StatusBadge, SafeImage, ...
  │   │   ├── student/                   # ProjectIntakeForm, ImageRedactionModal, PrivacySidebar, QualityScoreCard
  │   │   ├── admin/                     # AdminSubNav
  │   │   └── showcase/                  # ProjectGalleryCard
  │   ├── context/
  │   │   ├── persona-context.tsx        # Active demo persona persisted in localStorage
  │   │   └── toast-context.tsx          # Toast notifications
  │   └── lib/
  │       ├── api.ts                     # Fetch wrapper injecting X-Demo-Persona header
  │       └── types.ts                   # TypeScript interfaces mirroring Pydantic DTOs
  ```
- **Visual Screenshot Redaction (`ImageRedactionModal`):**
  - Renders the student's uploaded (or demo-sample) image onto an HTML5 `<canvas>`.
  - Allows dragging solid dark or heavy-pixelation rectangles over confidential KPI cards, logos, or table columns.
  - Exports the **permanently flattened bitmap** via `canvas.toBlob('image/png')` and uploads the sanitized raster file to the backend—guaranteeing underlying pixels never reach the public DOM.

### 3.2 Backend Architecture (`backend/`)
Built with **Python 3.12**, **FastAPI**, **Pydantic v2**, and **SQLAlchemy 2.0**.

- **Directory Structure:**
  ```text
  backend/
  ├── app/
  │   ├── main.py                        # FastAPI app factory, CORS, request-ID middleware, exception handlers
  │   ├── core/
  │   │   ├── config.py                  # pydantic-settings environment configuration
  │   │   ├── database.py                # SQLAlchemy 2.0 engine & SessionLocal (Neon pool_pre_ping ready)
  │   │   ├── security.py                # X-Demo-Persona resolver & role/ownership guards
  │   │   └── errors.py                  # Standardized domain error exceptions & HTTP status mapping
  │   ├── models/                        # SQLAlchemy 2.0 declarative models (9 core tables)
  │   ├── schemas/                       # Pydantic v2 Request/Response DTOs & strict validators
  │   ├── services/
  │   │   ├── state_machine.py           # Authoritative submission transition validator & guard checks
  │   │   ├── submission_service.py      # Project intake, draft updates, consent hashing & withdrawal
  │   │   ├── moderation_service.py      # Admin approve, revision, reject, publish, unpublish & rewards
  │   │   ├── gallery_service.py         # Strictly PUBLISHED-only public queries & attribution projection
  │   │   ├── stats_service.py           # Student & Admin KPI aggregations
  │   │   ├── project_service.py         # Project creation & image attachment
  │   │   ├── hashing.py                 # SHA-256 content hash for consent binding
  │   │   └── storage_service.py         # Magic-byte image verification & local disk persistence
  │   ├── repositories/                  # Query helpers for projects & submissions
  │   ├── simulator/                     # Module B: Deterministic Python Simulated AI Engine
  │   │       ├── engine.py              # Orchestrator combining all simulator steps
  │   │       ├── templates.py           # Vietnamese/technical domain templates per Course Category
  │   │       ├── title_generator.py     # 3-angle deterministic headline builder
  │   │       ├── content_generator.py   # Grounded 4-section story + social caption composer
  │   │       ├── privacy_scanner.py     # Regex + dictionary PII & corporate confidentiality detector
  │   │       ├── data_masker.py         # Context-preserving placeholder replacement engine
  │   │       └── quality_scorer.py      # 0-100 5-dimension rubric calculator & coaching recommender
  │   ├── api/v1/                        # Thin HTTP routers delegating all logic to services/
  │   └── seed/
  │       ├── seed_data.py               # Idempotent synthetic dataset (courses, personas, 6 demo projects)
  │       └── sample_images.py           # Generates 4 synthetic dashboard PNGs with Pillow
  ├── alembic/versions/0001_initial_schema.py # Initial 9-table migration
  └── entrypoint.sh                      # alembic upgrade head → seed → uvicorn
  ```
- **Thin Router / Rich Domain Service Principle:** FastAPI route handlers perform zero raw SQL mutations directly. All business invariants (`BR-01`–`BR-10`), content hash checks, consent creation, and audit logging execute atomically inside single SQLAlchemy database transactions within `services/`.

### 3.3 Database Layer (PostgreSQL & Neon Compatibility)
- **Local Demo Runtime:** Runs `postgres:16-alpine` inside Docker Compose with persistent volume `postgres_data`.
- **Neon Serverless Compatibility Guarantees:**
  - Uses PostgreSQL core `gen_random_uuid()` (built-in since PG 13; requires zero superuser extension privileges on Neon).
  - Uses standard `TIMESTAMPTZ`, `JSONB`, `TEXT`, `VARCHAR`, `INTEGER`, `BOOLEAN`, and declarative `CHECK` constraints.
  - Configures SQLAlchemy with `pool_pre_ping=True` and configurable `DATABASE_URL` supporting both local Docker (`postgresql+psycopg://datapot:<password>@db:5432/datapot_showcase`, value from `.env`) and Neon pooled TLS strings (`postgresql+psycopg://user:pass@ep-xyz.ap-southeast-1.aws.neon.tech/neondb?sslmode=require`).

### 3.4 Deterministic Simulated AI Engine (`app/simulator/`)
Runs 100% offline without any external LLM call. Every response carries `simulation_metadata = {"simulation": true, "engine": "rule-based", "version": "1.0"}`:
1. **Input Normalization:** Cleans whitespace, extracts bullet sentences from `raw_problem_note`, `raw_approach_note`, and `raw_insights_note`, and maps `course_code`, `industry_domain`, and `tools_tags` to Vietnamese domain lexicons.
2. **Title Simulator:** Synthesizes 3 distinct headlines using deterministic templates (*Outcome-oriented*, *Tech-Stack-oriented*, *Learner-Journey-oriented*).
3. **Content Simulator:** Composes `executive_summary`, `challenge_section`, `solution_section`, `insights_section`, and `social_caption` by weaving the student's actual sentences into course-specific technical framing (e.g., Power BI semantic modeling, Fabric Medallion architecture, Copilot prompt orchestration) **without injecting unstated numbers**.
4. **Privacy Detector:** Runs compiled regexes (`PII_EMAIL`, `PII_PHONE`, `PII_ID`, `CORP_FINANCE`, `CORP_SECRET`) and Vietnamese corporate prefix/dictionary matchers (`Công ty TNHH`, `CTCP`, `Tập đoàn`, `JSC`, plus synthetic enterprise names), assigning context-sensitive `CRITICAL` vs. `WARNING` severity based on `cohort_type` and `data_origin`.
5. **Sensitive Data Masker:** Replaces matched character spans (or exact token matches) with human-readable Vietnamese placeholders (`[Email cá nhân đã ẩn]`, `[Doanh nghiệp cùng ngành]`, `[Số liệu kinh doanh đã chuẩn hóa]`) while preserving surrounding sentence structure.
6. **Quality Scorer & Coach:** Computes a transparent `0–100` score across 5 weighted dimensions (*Problem Clarity 20*, *Technical Specificity 25*, *Insights Depth 20*, *Visual Completeness 20*, *Privacy Readiness 15*) and emits targeted coaching bullets for any deficient dimension.

### 3.5 Local File Storage (`backend/storage/`)
- Directory layout mounted as a Docker volume (`showcase_storage:/app/storage`):
  - `/app/storage/samples/` — 4 pre-rendered synthetic dashboard `PNG` screenshots bundled with the repo for 1-click demo selection.
  - `/app/storage/uploads/` — UUID-named validated static images (`{uuid4}.{ext}`) uploaded or canvas-redacted by students.
- Served through a controlled FastAPI read endpoint (`GET /api/v1/files/{filename}`) that enforces path normalization, strict image `Content-Type`, and `X-Content-Type-Options: nosniff`.

### 3.6 API Communication Pattern
- **Browser → Backend:** Client-side workspace actions (form submission, AI simulation, masking, moderation decisions, gallery filters) call `NEXT_PUBLIC_API_URL` (`http://localhost:8000/api/v1`), attaching `X-Demo-Persona: <persona_key>`.
- **Next.js Server → Backend (optional SSR fetches):** Uses internal Docker DNS `INTERNAL_API_URL` (`http://backend:8000/api/v1`) so Public Showcase pages can render cleanly inside containers as well as in the host browser.
- **Standardized Error Contract:** All non-2xx responses return a predictable JSON envelope (`{"error": {"code": "...", "message": "...", "details": ...}}`) enabling crisp UI feedback banners.

---

## 4. Main Submission Workflow Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant FE as Next.js Frontend
    participant API as FastAPI Backend
    participant Sim as Python Simulated AI
    participant DB as PostgreSQL 16
    actor Admin
    actor Visitor as Public Visitor

    Student->>FE: Fill guided notes + upload/redact static screenshot
    FE->>API: POST /api/v1/projects + POST /images (X-Demo-Persona: student)
    API->>DB: Insert Project + Submission (status = DRAFT)
    Student->>FE: Click "Generate Showcase Draft with AI"
    FE->>API: POST /api/v1/submissions/{id}/simulate-ai
    API->>Sim: Generate titles, story, privacy findings & quality score
    Sim-->>API: Deterministic content + CRITICAL privacy findings (Risk = HIGH)
    API->>DB: Upsert GeneratedContent + PrivacyFindings (status = AI_GENERATED)
    API-->>FE: Return AI draft, Quality Score & highlighted red alerts

    Student->>FE: Click "Mask All Sensitive Data" & refine story
    FE->>API: POST /api/v1/submissions/{id}/privacy/mask
    API->>Sim: Mask tokens & recalculate risk/score
    API->>DB: Mark findings MASKED, update content_hash (0 CRITICAL, score recomputed)
    API-->>FE: Unlock Consent Gate

    Student->>FE: Check 3 Consent boxes & click "Approve & Submit"
    FE->>API: POST /api/v1/submissions/{id}/approve-content
    API->>DB: Verify 0 CRITICAL + hash -> Insert StudentConsent v1, status = PENDING_REVIEW

    Admin->>FE: Open Moderation Inspector (X-Demo-Persona: admin)
    FE->>API: GET /api/v1/admin/submissions/{id}
    API-->>FE: Content preview + Privacy Report + StudentConsent Receipt
    Admin->>FE: Approve & Publish (toggle Featured Highlight)
    FE->>API: POST /api/v1/admin/submissions/{id}/approve & /publish
    API->>DB: Verify active StudentConsent -> status = PUBLISHED, insert PublicationRecord, +100 pts & Badge

    Visitor->>FE: Browse "Góc sản phẩm học viên"
    FE->>API: GET /api/v1/gallery/projects?course_code=POWER_BI
    API->>DB: SELECT strictly WHERE status = 'PUBLISHED' AND pub.is_active = TRUE
    API-->>FE: Sanitized, attribution-safe published project cards
```

---

## 5. Local Deployment Architecture (Docker Compose)

The entire platform runs locally with a single command (`docker compose up --build`) using three orchestrated containers and zero external accounts.

### 5.1 Container Topology

| Service | Base Image | Internal / Host Port | Responsibility | Health / Startup Dependency |
| :--- | :--- | :--- | :--- | :--- |
| `db` | `postgres:16-alpine` | `5432:5432` | Relational store (`datapot_showcase`), persistent volume `postgres_data` | `pg_isready -U datapot -d datapot_showcase` |
| `backend` | `python:3.12-slim` | `8000:8000` | FastAPI REST server, SQLAlchemy schema init + idempotent synthetic seed on startup, local `/app/storage` volume | Waits for `db` healthy; exposes `/api/v1/health` |
| `frontend` | `node:20-alpine` | `3000:3000` | Next.js TypeScript UI serving Student Portal, Admin Dashboard, and Public Showcase | Waits for `backend` healthy |

### 5.2 Environment Variables Contract (`.env.example`)

```dotenv
# Database (Local Docker default; swap with Neon sslmode=require URL for cloud)
POSTGRES_USER=datapot
POSTGRES_PASSWORD=datapot_local_dev
POSTGRES_DB=datapot_showcase
DATABASE_URL=postgresql+psycopg://datapot:datapot_local_dev@db:5432/datapot_showcase

# Backend Configuration
APP_ENV=development
DEMO_AUTH_ENABLED=true
STORAGE_DIR=/app/storage
MAX_UPLOAD_SIZE_MB=5
CORS_ORIGINS=http://localhost:3000

# Frontend Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
INTERNAL_API_URL=http://backend:8000/api/v1
NEXT_PUBLIC_DEFAULT_PERSONA=public-visitor
```

### 5.3 Startup & Zero-Touch Seeding Lifecycle
1. `docker compose up --build` starts `db` (`postgres:16-alpine`) and waits until `pg_isready` passes.
2. `backend` runs `entrypoint.sh`: creates `/app/storage/samples` and `/app/storage/uploads`, runs `alembic upgrade head` (9 tables), then the **idempotent synthetic data seeder** (`python -m app.seed.seed_data`): 4 Datapot courses, 5 synthetic student profiles (2 switchable demo students + 3 alumni), 4 generated sample PNGs, and **6 curated demo projects** — 3 `PUBLISHED` (2 highlighted), 1 `PENDING_REVIEW`, 1 `REVISION_REQUESTED`, 1 `AI_GENERATED` with synthetic PII. Seeding is skipped if projects already exist.
3. `frontend` launches on `http://localhost:3000`.

> [!WARNING]
> The Docker Compose path has been validated statically (Compose file, Dockerfiles, entrypoint, offline Alembic DDL) but **has not been executed end-to-end on the development host**, because Docker is not installed there. See `docs/KNOWN_LIMITATIONS.md`.
