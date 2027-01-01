# Technical Implementation Plan — Datapot Showcase

- **Document ID:** `PLAN-DATAPOT-SHOWCASE-05`
- **Author Role:** Technical Lead
- **Companion Specifications:** `docs/PROJECT_STRUCTURE.md`, `docs/TEST_STRATEGY.md`, `docs/ARCHITECTURE.md`, `docs/DATABASE_DESIGN.md`, `docs/API_DESIGN.md`, `docs/UI_UX_SPECIFICATION.md`

---

## 1. Execution Guardrails & Milestone Dependency Graph

To keep the prototype lean, reliable, and interview-ready, implementation strictly follows six Technical Lead guardrails:
1. **Small, Cohesive Modular Monolith:** Single FastAPI backend + single Next.js frontend + single PostgreSQL database (zero microservices, queues, or background brokers).
2. **Frictionless Demo Auth:** Header-driven `X-Demo-Persona` context switcher (`student-open-01`, `student-corp-01`, `admin-mod-01`, `public-visitor`) backed by strict server-side role and ownership guards.
3. **100% Deterministic Offline Simulated AI:** Pure Python rule, regex, dictionary, and template composition (`< 50 ms`, zero external AI APIs).
4. **Pure-Service Testability:** Domain rules, state machine transitions, hashing, privacy detection, and rubric scoring live in framework-independent Python service modules testable without HTTP or browser overhead.
5. **Zero Unnecessary Tables:** Strictly the 9 Neon-compatible PostgreSQL tables defined in `docs/DATABASE_DESIGN.md`.
6. **Zero Dead-End Screens:** All 15 UI screens implement explicit loading, empty, error, and recovery navigation states.

```mermaid
flowchart LR
    M1["M1: Project Scaffolding"] --> M2["M2: DB & Backend Foundation"]
    M2 --> M3["M3: Student Portal UI & Intake"]
    M2 --> M4["M4: Simulated AI Engine"]
    M3 --> M7["M7: End-to-End Integration & Seed"]
    M4 --> M5["M5: Admin Dashboard"]
    M4 --> M6["M6: Public Showcase"]
    M5 --> M7
    M6 --> M7
    M7 --> M8["M8: Testing & Final Polish"]
```

---

## 2. Engineering Standards & Operational Runbook

### 2.1 Folder Structure & Coding Conventions
Full directory layout and module boundaries are specified in `docs/PROJECT_STRUCTURE.md`:
- **Backend (`backend/app/`):** Python 3.12, full type hints, centralized `StrEnum` constants (`core/enums.py`), thin FastAPI routers (`api/v1/`), transactional domain services (`services/`), pure-Python offline simulator (`services/simulator/`), SQLAlchemy 2.0 `Mapped[...]` ORM (`models/`), and Pydantic v2 DTOs with `extra="forbid"` (`schemas/`).
- **Frontend (`frontend/src/`):** Next.js App Router, TypeScript `"strict": true` (zero `any`), Tailwind CSS + `shadcn/ui` tokens matching `docs/DESIGN_SYSTEM.md`, centralized `api.ts` client injecting `X-Demo-Persona`, and shared `StatusBadge` / `PrivacyRiskBadge` / `RoleGuardCard` components.

### 2.2 API Error Response Format & Logging Conventions
- **Uniform Error Envelope (`app/core/errors.py`):** Every `4xx`/`5xx` response returns `{"error": {"code": "<DOMAIN_CODE>", "message": "<Human-readable message>", "request_id": "<id>", "details": {...}}}`.
- **Structured Privacy-Safe Logging (`app/core/logging.py`):** Single-line structured logs written to `stdout` carrying `timestamp`, `level`, `request_id`, `actor_persona`, `actor_role`, `event`, `submission_id`, `from_status`, `to_status`, and `duration_ms`—**never logging** raw uploaded bytes or unmasked `privacy_findings.matched_excerpt` strings.

### 2.3 Database Migration Strategy
- **Tooling:** **Alembic** (`backend/alembic/`) paired with SQLAlchemy 2.0 metadata.
- **Neon-Compatible DDL Discipline:** Migration `0001_initial_schema.py` creates all 9 tables using native `gen_random_uuid()`, `TIMESTAMPTZ`, `JSONB`, declarative `CHECK` constraints (avoiding rigid PostgreSQL `CREATE TYPE ... AS ENUM` DDL that complicates Neon pooled migrations), B-tree/partial unique indexes, and `GIN` index on `projects.tools_tags`.
- **Automated Container Boot Migration:** `backend/entrypoint.sh` executes `alembic upgrade head` automatically once PostgreSQL passes healthcheck, ensuring zero manual SQL steps for evaluators.

### 2.4 Test & Seed Data Strategy
Detailed in `docs/TEST_STRATEGY.md`:
- **4-Layer Test Pyramid:** (1) Pure Python unit tests for FSM, simulator, regex scanner, masker, rubric scorer, and Pillow magic-byte validator; (2) FastAPI + isolated test DB integration tests proving all 4 governance invariants; (3) Frontend `tsc --noEmit`, `next lint`, and `next build`; (4) Automated closed-loop E2E HTTP smoke journey.
- **Idempotent Synthetic Seeder (`app/seed/`):** Generates 4 synthetic `1280x800` `PNG` dashboard screenshots via `Pillow` (`sample_images.py`) and seeds 4 courses, demo student personas (`OPEN` & `CORPORATE`), and 10 realistic synthetic Vietnamese projects spanning all 8 workflow states (`seed_data.py`). Skips automatically if data exists; resets cleanly via `--reset`.

### 2.5 Local Development Commands

#### Full-Stack One-Command Demo Mode (Docker Compose)
```powershell
# From repository root: datapot-showcase/
Copy-Item .env.example .env -ErrorAction SilentlyContinue
docker compose up --build

# View structured backend logs
docker compose logs -f backend

# Reset database & storage back to pristine 10-project interview baseline
docker compose exec backend python -m app.seed.seed_data --reset

# Tear down containers and volumes
docker compose down -v
```
- **Frontend UI:** `http://localhost:3000`
- **Backend API & OpenAPI Docs:** `http://localhost:8000/api/v1/health` · `http://localhost:8000/docs`

#### Hybrid Local Hot-Reload Mode (Windows PowerShell)
```powershell
# 1. Start only local PostgreSQL 16 in Docker
docker compose up -d db

# 2. Backend hot-reload (Terminal 1)
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
python -m app.seed.seed_data
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 3. Frontend hot-reload (Terminal 2)
cd frontend
npm install
npm run dev

# 4. Run full automated test & typecheck suites
pytest ../tests -v
npm run typecheck; npm run build
```

---

## 3. Milestone-by-Milestone Execution Plan

---

### Milestone 1: Project Scaffolding

- **Objective:** Establish the runnable monorepo skeleton (`backend/`, `frontend/`, `docker-compose.yml`, `.env.example`), design tokens, base `shadcn/ui` primitives, global navigation shell with the **Demo Persona Switcher**, and container healthcheck wiring.
- **Files and Modules Involved:**
  - Root: `docker-compose.yml`, `.env.example`, `.gitignore`
  - Backend: `backend/Dockerfile`, `backend/requirements.txt`, `backend/pyproject.toml`, `backend/entrypoint.sh`, `backend/app/main.py`, `backend/app/core/config.py`, `backend/app/core/logging.py`, `backend/app/core/errors.py`, `backend/app/api/v1/health.py`
  - Frontend: `frontend/Dockerfile`, `frontend/package.json`, `frontend/tsconfig.json`, `frontend/tailwind.config.ts`, `frontend/src/app/globals.css`, `frontend/src/app/layout.tsx`, `frontend/src/app/not-found.tsx`, `frontend/src/context/persona-context.tsx`, `frontend/src/lib/api.ts`, `frontend/src/lib/types.ts`, `frontend/src/components/ui/*`, `frontend/src/components/shared/GlobalNavbar.tsx`, `frontend/src/components/shared/PersonaSwitcher.tsx`
- **Dependencies:** Approved specifications in `docs/` (no code dependencies).
- **Implementation Tasks:**
  1. Configure `docker-compose.yml` with `db` (`postgres:16-alpine` + `pg_isready` healthcheck), `backend` (`python:3.12-slim` on `:8000`), and `frontend` (`node:20-alpine` on `:3000`) plus named volumes `postgres_data` and `showcase_storage`.
  2. Scaffold FastAPI app factory with CORS, `X-Request-ID` correlation logging middleware, uniform `ErrorEnvelope` exception handlers, and `GET /api/v1/health`.
  3. Scaffold Next.js TypeScript + Tailwind CSS project, configure `DESIGN_SYSTEM.md` slate/blue/purple CSS tokens, install core `shadcn/ui` primitives (`Button`, `Card`, `Badge`, `Tabs`, `Table`, `Dialog`, `Select`, `Switch`, `Textarea`, `Input`, `Checkbox`), and build the sticky header + `PersonaSwitcher` (`X-Demo-Persona` persisted in `localStorage`).
- **Task Checklist:**
  - [ ] Write `.env.example` and finalize `docker-compose.yml` service definitions, volumes, and healthchecks. *(Files written and YAML structure validated; awaiting live `docker compose up --build` verification on a host with Docker installed.)*
  - [x] Create `backend/Dockerfile`, `requirements.txt`, `app/core/config.py`, `app/core/logging.py`, and `app/core/errors.py`. *(Verified locally via Python 3.12 venv, `ruff check`, live Uvicorn startup, and `pytest`; container image build pending Docker host.)*
  - [x] Implement `GET /api/v1/health` and standardized `DomainError` / `422` JSON error handlers. *(Verified via live HTTP requests and `tests/unit/test_health_and_errors.py` — 7/7 passed.)*
  - [x] Initialize Next.js + TypeScript + Tailwind + `shadcn/ui` primitives in `frontend/`. *(Verified via `npm run typecheck`, `npm run lint`, and `npm run build` — 0 errors.)*
  - [x] Implement `PersonaProvider`, `api.ts` fetch wrapper attaching `X-Demo-Persona`, `GlobalNavbar`, `PersonaSwitcher`, and zero-dead-end `not-found.tsx`. *(Verified across all 14 compiled App Router routes.)*
- **Milestone 1 Verification Progress (2026-12-31):**
  - **Passed:** Frontend `typecheck` / `lint` / `next build`, Backend `uvicorn` startup, `GET /api/v1/health` (`200` + `X-Request-ID`), `404`/`DomainError` JSON envelope, `pytest` (`7/7`), `ruff` (`0` errors), SQLAlchemy 2.0 + `psycopg` + Alembic configuration load, `docker-compose.yml` YAML validation.
  - **Blocked by Local Environment:** Live PostgreSQL `SELECT 1` connectivity test and `docker compose up --build` could not be executed because neither Docker nor a local PostgreSQL service is installed on the current Windows host (`docker` command not found; port `5432` closed).
- **Expected Output:** Running containers where `frontend` (`:3000`) renders the light B2B SaaS shell and `PersonaSwitcher`, successfully querying `backend` (`:8000/api/v1/health`).
- **Acceptance Criteria:**
  - `GET /api/v1/health` returns `200 {"status": "ok"}` with `X-Request-ID` header.
  - Invalid routes or forced errors return the exact `{"error": {"code", "message", "request_id", "details"}}` JSON envelope.
  - `frontend` compiles with `tsc --noEmit` (`0` errors) and switches active persona cleanly in UI state.
- **Testing Requirements:** Smoke test on `/api/v1/health` and error envelope serializer unit test; `npm run typecheck` on `frontend/`.

---

### Milestone 2: Database and Backend Foundation

- **Objective:** Implement the 9 Neon-compatible PostgreSQL SQLAlchemy models, Alembic migration `0001_initial_schema.py`, Demo Persona RBAC guards, authoritative `StateMachine` (`T01`–`T15`), SHA-256 content hasher, Pillow raster file storage service, and foundational Project/Auth CRUD endpoints.
- **Files and Modules Involved:**
  - `backend/alembic.ini`, `backend/alembic/env.py`, `backend/alembic/versions/0001_initial_schema.py`
  - `backend/app/core/database.py`, `backend/app/core/enums.py`, `backend/app/core/security.py`
  - `backend/app/models/*.py` (all 9 entity models)
  - `backend/app/schemas/auth.py`, `backend/app/schemas/project.py`, `backend/app/schemas/submission.py`
  - `backend/app/services/hashing.py`, `backend/app/services/state_machine.py`, `backend/app/services/storage_service.py`, `backend/app/services/project_service.py`, `backend/app/services/submission_service.py`, `backend/app/services/stats_service.py`
  - `backend/app/api/v1/auth.py`, `backend/app/api/v1/projects.py`, `backend/app/api/v1/files.py`, `backend/app/api/v1/submissions.py`, `backend/app/api/v1/stats.py`
  - `backend/app/seed/sample_images.py` (baseline courses, demo student rows & 4 synthetic sample PNGs)
- **Dependencies:** Milestone 1.
- **Implementation Tasks:**
  1. Author the 9 SQLAlchemy 2.0 models (`courses`, `students`, `projects`, `project_submissions`, `generated_contents`, `privacy_findings`, `student_consents`, `admin_moderations`, `publication_records`) and Alembic migration `0001_initial_schema.py` with all `CHECK` constraints, partial unique active-consent index, and GIN tags index.
  2. Implement `security.py` (`X-Demo-Persona` lookup, `require_student`, `require_admin`, `verify_project_owner`).
  3. Implement `StateMachine` (`T01`–`T15` transition table, editable-state assertions, invalid transition `409`/`403` guards) and `hashing.py` (`compute_content_hash`).
  4. Implement `StorageService` enforcing extension denylist (`.pbix`, `.xlsx`, `.csv`, `.parquet`, `.svg`, `.zip`), `≤ 5 MB` cap, Pillow magic-byte format verification (`PNG`/`JPEG`/`WEBP`), EXIF stripping, UUID storage naming, and safe `GET /api/v1/files/{filename}` serving (`nosniff`).
  5. Implement `/auth/personas`, `/auth/me`, `/projects` CRUD + `/images` upload/sample attach, `/submissions/{id}/content`, `/submissions/{id}/approve-content`, `/submissions/{id}/withdraw`, and `/stats/student`.
- **Task Checklist:**
  - [ ] Implement all 9 SQLAlchemy models and verify `alembic upgrade head` against PostgreSQL 16. *(All 9 SQLAlchemy 2.0 models and `0001_initial_schema.py` implemented; PostgreSQL DDL verified offline via `alembic upgrade head --sql` and relational schema verified in `pytest`; live `alembic upgrade head` against PostgreSQL 16 pending a Docker/PostgreSQL host.)*
  - [x] Implement `X-Demo-Persona` auth resolver and role/ownership dependencies. *(Verified via `test_authorization_and_strict_schema_validation_rules`.)*
  - [x] Implement `StateMachine` (`T01`–`T15`) and `compute_content_hash` pure functions. *(Verified via `tests/unit/test_state_machine.py` — 29/29 passed.)*
  - [x] Implement `StorageService` with Pillow raster verification, EXIF stripping, and synthetic sample PNG generator. *(Verified via `tests/unit/test_storage_validation.py` — 10/10 passed.)*
  - [x] Expose `/auth/*`, `/projects/*`, `/files/*`, `/submissions/*` (edit/consent/withdraw), `/admin/*`, `/gallery/*`, and `/stats/*` endpoints. *(All 35 `/api/v1` endpoints registered and verified via `tests/integration/test_workflow_and_governance_api.py`.)*
- **Expected Output:** Fully migrated 9-table PostgreSQL database and working backend API enforcing ownership, file safety, consent hashing, and state transitions.
- **Acceptance Criteria:**
  - All 9 tables, FKs, `CHECK` constraints, and indexes match `docs/DATABASE_DESIGN.md`.
  - Uploading `.pbix`, `.xlsx`, `.csv`, `.svg`, or renamed non-image files returns `422 UNSUPPORTED_FILE_TYPE` / `INVALID_IMAGE_PAYLOAD`.
  - Unknown `X-Demo-Persona` returns `401`; cross-student access or role escalation returns `403`; editing a `PENDING_REVIEW` record returns `409`.
- **Testing Requirements:** `tests/unit/test_state_machine.py` and `tests/unit/test_storage_validation.py` passing 100%.

---

### Milestone 3: Student Portal

- **Objective:** Implement all **6 Student Portal screens** (`SCR-STU-01` through `SCR-STU-06`), including the browser HTML5 Canvas Screenshot Redaction/Blur Tool, side-by-side content review editor, and 3-checkbox Student Consent Gate.
- **Files and Modules Involved:**
  - `frontend/src/app/student/page.tsx` (`SCR-STU-01`)
  - `frontend/src/app/student/new/page.tsx` & `submissions/[id]/intake/page.tsx` (`SCR-STU-02`)
  - `frontend/src/app/student/submissions/[id]/processing/page.tsx` (`SCR-STU-03`)
  - `frontend/src/app/student/submissions/[id]/results/page.tsx` (`SCR-STU-04`)
  - `frontend/src/app/student/submissions/[id]/edit/page.tsx` (`SCR-STU-05`)
  - `frontend/src/app/student/submissions/[id]/page.tsx` (`SCR-STU-06`)
  - `frontend/src/components/student/*` (`ProjectIntakeForm`, `SampleImagePicker`, `ImageRedactionModal`, `ContentEditorPane`, `PrivacySidebar`, `QualityScoreCard`, `ConsentGateCard`, `LifecycleStepper`)
- **Dependencies:** Milestones 1 & 2 (uses deterministic simulator endpoint contract finalized in Milestone 4).
- **Implementation Tasks:**
  1. Build **Student Dashboard (`SCR-STU-01`)** with 4 KPI cards, conditional `REVISION_REQUESTED` action banner, filterable Submission History table, and Earned Digital Badges & Points Milestone shelf.
  2. Build **New Project Submission (`SCR-STU-02`)** with Course Category radio cards, `OPEN`/`CORPORATE` cohort toggle (auto-defaulting `CORPORATE` → `ANONYMIZED_ORG`), guided 3-prompt `<Textarea>` inputs with counters, static image dropzone (with inline blocked-file guidance), 1-click Synthetic Sample Picker, and **`ImageRedactionModal`** exporting flattened PNG blobs via `<canvas>`.
  3. Build **Submission Processing (`SCR-STU-03`)** (4-step deterministic pipeline checklist + retry recovery) and **AI Simulation Results (`SCR-STU-04`)** (Quality Score ring, Privacy Risk summary, 1-click `"Mask All"`, Title Candidates preview, Coaching list).
  4. Build **Student Content Editor & Consent Gate (`SCR-STU-05`)** (collapsible raw notes, pinned moderator feedback banner, editable 4-section narrative + social caption, sticky Privacy & Quality sidebar, and 3-checkbox Consent card disabled whenever open `CRITICAL` findings > 0).
  5. Build **Submission Status Page (`SCR-STU-06`)** with 4-step lifecycle stepper, verified Consent Receipt card, copy social post / portfolio link controls, and self-service Withdraw / Unpublish confirmation dialogs.
- **Task Checklist:**
  - [x] Implement `SCR-STU-01` Student Dashboard & Recognition Shelf with loading/empty/error states. *(Verified via live backend API & E2E browser run.)*
  - [x] Implement `SCR-STU-02` Guided Intake Form, Sample Picker, and HTML5 Canvas `ImageRedactionModal` (flattened bitmap upload). *(Verified with React Hook Form + Zod, real PNG upload, and live API persistence.)*
  - [x] Implement `SCR-STU-03` Processing checklist screen and `SCR-STU-04` AI Diagnostic Results screen. *(Verified 4-step pipeline, `rule-based v1.0` metadata badge, and quality/privacy cards.)*
  - [x] Implement `SCR-STU-05` Split-Pane Content Editor, live Privacy/Quality sidebar, and 3-checkbox Consent Gate. *(Verified consent gate lock while CRITICAL > 0, 1-click Mask All raising score `82 → 97`, inline edit re-scoring, and Consent v1 signing.)*
  - [x] Implement `SCR-STU-06` Submission Status Page, Consent Receipt display, and Withdraw / Revoke Consent flows. *(Verified Pending Review status, active Consent v1 receipt, and workflow timeline.)*
- **Expected Output:** Complete, responsive 6-screen Student Portal with zero dead ends across desktop and mobile viewports.
- **Acceptance Criteria:**
  - Selecting `CORPORATE` cohort automatically selects `ANONYMIZED_ORG` attribution.
  - Drawing redaction boxes in `ImageRedactionModal` uploads a permanently flattened raster PNG.
  - Consent submit button stays disabled until all `CRITICAL` alerts are resolved and all 3 consent boxes are checked.
- **Testing Requirements:** TypeScript strict compilation (`tsc --noEmit`) + manual/automated verification of form validation, blocked `.pbix`/`.xlsx` error banner, and role-guard card when viewing `/student` as `PUBLIC` or `ADMIN`.

---

### Milestone 4: Simulated AI Engine

- **Objective:** Build the 100% offline, deterministic Python **Simulated AI Engine** (`Module B`) delivering title generation, grounded 4-part case-study & social caption generation, PII & corporate confidentiality scanning, context-preserving masking, and `0–100` rubric quality scoring + recommendations.
- **Files and Modules Involved:**
  - `backend/app/services/simulator/templates.py`
  - `backend/app/services/simulator/title_generator.py`
  - `backend/app/services/simulator/content_generator.py`
  - `backend/app/services/simulator/privacy_scanner.py`
  - `backend/app/services/simulator/data_masker.py`
  - `backend/app/services/simulator/quality_scorer.py`
  - `backend/app/services/simulator/engine.py`
  - `backend/app/schemas/simulator.py`
  - `backend/app/api/v1/submissions.py` (`/simulate-ai`, `/privacy/scan`, `/privacy/mask`)
- **Dependencies:** Milestone 2.
- **Implementation Tasks:**
  1. Author course-specific Vietnamese & technical domain templates (`POWER_BI`, `FABRIC`, `AI_COPILOT`, `DATA_ANALYTICS`) in `templates.py`.
  2. Implement `title_generator.py` (3 distinct headline angles) and `content_generator.py` (synthesizing `executive_summary`, `challenge_section`, `solution_section`, `insights_section`, and `social_caption` strictly from student input notes and tags without inventing unstated numbers).
  3. Implement `privacy_scanner.py` detecting `PII_EMAIL`, `PII_PHONE`, `PII_ID`, `CORP_NAME`, `CORP_FINANCE`, and `CORP_SECRET` with exact `field_name`, `char_start`/`char_end`, context-aware `CRITICAL` vs. `WARNING` severity, and `LOW`/`MEDIUM`/`HIGH` aggregate risk calculation.
  4. Implement `data_masker.py` supporting `"ALL"` and `"SELECTED"` finding masking with readable Vietnamese domain placeholders (`[Doanh nghiệp cùng ngành]`, `[Số liệu kinh doanh đã chuẩn hóa]`, `[Email cá nhân đã ẩn]`, etc.).
  5. Implement `quality_scorer.py` computing the 5-dimension `0–100` score (*Problem 20*, *Technical 25*, *Insights 20*, *Visuals 20*, *Privacy 15*) and actionable Vietnamese improvement recommendations, then wire `/simulate-ai` (`T03`), `/privacy/scan`, and `/privacy/mask` (`T04`/`T10`).
- **Task Checklist:**
  - [x] Implement deterministic 3-angle `title_generator.py` and grounded 4-section `content_generator.py` in `backend/app/simulator/`. *(Verified via `tests/unit/test_content_and_title_sim.py` across Power BI, Fabric, AI & Copilot, Data Analytics, and General tracks.)*
  - [x] Implement regex + Vietnamese corporate entity `privacy_scanner.py` with `OPEN` vs. `CORPORATE` severity rules (emails, phones, API keys/tokens, passwords, seeded companies, customer info & exact financials). *(Verified via `tests/unit/test_privacy_scanner.py`.)*
  - [x] Implement `data_masker.py` (`ALL` and `SELECTED` modes) preserving original content separately and verify re-scan clears critical flags. *(Verified via `tests/unit/test_data_masker.py`.)*
  - [x] Implement explainable 5-dimension `quality_scorer.py` (`0–100`) and rule-triggered coaching recommender. *(Verified via `tests/unit/test_quality_scorer.py`.)*
  - [x] Wire `SimulatedAIEngine` (emitting `{"simulation": true, "engine": "rule-based", "version": "1.0"}`) into `POST /simulate-ai`, `POST /privacy/scan`, `POST /privacy/mask`, and `PATCH /content`. *(Verified via `tests/integration/test_workflow_and_governance_api.py`.)*
- **Expected Output:** Sub-50ms deterministic offline AI pipeline integrated with PostgreSQL `generated_contents` and `privacy_findings`.
- **Acceptance Criteria:**
  - Repeated calls with identical inputs produce byte-identical outputs in `< 100 ms` with zero network calls.
  - No unstated numeric KPIs appear in generated sections (`groundedness`).
  - One-click `"Mask All"` resolves all `CRITICAL` findings and boosts the `privacy_readiness` sub-score (+15 pts).
- **Testing Requirements:** `tests/unit/test_content_and_title_sim.py`, `tests/unit/test_privacy_scanner.py`, `tests/unit/test_data_masker.py`, and `tests/unit/test_quality_scorer.py` passing 100%.

---

### Milestone 5: Admin Dashboard

- **Objective:** Implement the backend moderation, publication, audit history, and admin analytics endpoints alongside all **6 Admin Dashboard screens/views** (`SCR-ADM-01` through `SCR-ADM-06`).
- **Files and Modules Involved:**
  - Backend: `backend/app/schemas/moderation.py`, `backend/app/schemas/stats.py`, `backend/app/services/moderation_service.py`, `backend/app/services/stats_service.py`, `backend/app/api/v1/admin.py`, `backend/app/api/v1/stats.py`
  - Frontend: `frontend/src/app/admin/page.tsx` (`SCR-ADM-01`), `frontend/src/app/admin/queue/page.tsx` (`SCR-ADM-02`), `frontend/src/app/admin/submissions/[id]/page.tsx` (`SCR-ADM-03`, `SCR-ADM-04`, `SCR-ADM-05`), `frontend/src/app/admin/history/page.tsx` (`SCR-ADM-06`), `frontend/src/components/admin/*`
- **Dependencies:** Milestones 2 & 4.
- **Implementation Tasks:**
  1. Implement `ModerationService` enforcing all FSM guards for `approve` (`T07`), `request_revision` (`T08`/`T13`, deactivating prior consent & incrementing `revision_number`), `reject` (`T09`, terminal), `publish` (`T12` + optional atomic `approve_and_publish`, creating `publication_records` with required `consent_id` + `approval_moderation_id`, and idempotently granting badge + `+100` `showcase_points` via `projects.reward_granted`), `toggle_highlight`, `unpublish` (`T14a`), and `restore` (`T15`, blocked if student revoked consent).
  2. Implement `GET /stats/admin` returning overview KPIs, 8-state funnel counts, published counts per course, approval rate, average quality score, and total masked sensitive findings.
  3. Build **Admin Overview (`SCR-ADM-01`)** with clickable KPI filter cards, CSS/SVG funnel & course charts, governance health strip, and oldest-pending preview table.
  4. Build **Moderation Queue (`SCR-ADM-02`)** with status tabs, course/cohort/privacy-risk filters, and sort controls.
  5. Build **Submission Detail Inspector (`SCR-ADM-03`)**, **Privacy Findings Tab (`SCR-ADM-04`)**, **Decision Action Panel & Structured Reason Modals (`SCR-ADM-05`)** (with quick constructive Vietnamese feedback templates), and **Global Moderation History (`SCR-ADM-06`)**.
- **Task Checklist:**
  - [x] Implement `ModerationService` (`approve`, `request-revision`, `reject`, `publish`, `highlight`, `unpublish`, `restore`) + idempotent reward logic. *(Verified via `pytest` integration suite & live browser flow.)*
  - [x] Expose `/api/v1/admin/*` and `GET /api/v1/stats/admin` with strict `require_admin` guard. *(Verified via API tests & live browser run.)*
  - [x] Build `SCR-ADM-01` Admin Overview & Analytics and `SCR-ADM-02` Filterable Moderation Queue. *(Verified clickable KPI cards, 8-state funnel, course breakdown, and multi-facet queue filters.)*
  - [x] Build `SCR-ADM-03` Submission Detail Inspector (with Raw-vs-Final comparison toggle & Verified Consent Receipt) and `SCR-ADM-04` Privacy Findings Audit tab. *(Verified raw vs masked comparison & `MASKED` audit table.)*
  - [x] Build `SCR-ADM-05` Approval / Revision / Rejection / Publish / Takedown modals and `SCR-ADM-06` Global Moderation History table. *(Verified Approve & Publish with Highlight toggle and full audit trail.)*
- **Expected Output:** Complete internal governance and curation workspace enforcing mandatory feedback, read-only respect for student prose, consent verification, and instant publishing/takedown.
- **Acceptance Criteria:**
  - Admin cannot edit student narrative prose (`403`), cannot publish without active matching-hash consent (`409`), and cannot restore a student-revoked unpublish (`403`).
  - Requesting revision or rejecting requires a structured category + `≥ 10` char note (`422` if empty).
  - Publishing awards `+100` points and Digital Badge once (re-publishing after admin takedown never duplicates points).
- **Testing Requirements:** `tests/integration/test_admin_moderation_api.py` and `tests/integration/test_governance_invariants.py` passing 100%.

---

### Milestone 6: Public Showcase

- **Objective:** Implement the strictly `PUBLISHED`-only public gallery backend service and all **3 Public Showcase screens/views** (`SCR-PUB-01`, `SCR-PUB-02`, `SCR-PUB-03` — *"Góc sản phẩm học viên"*).
- **Files and Modules Involved:**
  - Backend: `backend/app/schemas/gallery.py`, `backend/app/services/gallery_service.py`, `backend/app/api/v1/gallery.py`
  - Frontend: `frontend/src/app/page.tsx` (`SCR-PUB-01` & `SCR-PUB-03`), `frontend/src/app/showcase/[slug]/page.tsx` (`SCR-PUB-02`), `frontend/src/components/showcase/*`
- **Dependencies:** Milestones 2 & 5.
- **Implementation Tasks:**
  1. Implement `GalleryService` enforcing the triple public visibility predicate (`status == 'PUBLISHED' AND publication_records.is_active == TRUE AND student_consents.is_active == TRUE`) across `/gallery/courses`, `/gallery/highlights`, `/gallery/projects` (combinable keyword `q`, `course_code`, `industry_domain`, `tag`, `highlighted_only`, `sort`), and `/gallery/projects/{public_slug}`.
  2. Enforce `PublicProjectCardDTO` and `PublicProjectDetailDTO` projection omitting raw notes, student email, privacy findings, and internal notes—and suppressing `company_label` / `cohort_code` whenever `approved_attribution_mode == 'ANONYMIZED_ORG'`.
  3. Build **Gallery Landing Page (`SCR-PUB-01`)** with compact editorial hero, `"Chia sẻ dự án của bạn"` CTA, **Featured Project Highlights** spotlight strip, Course Category tabs with live counts, and 3-column responsive card grid.
  4. Build **URL-Synced Search & Multi-Facet Filter Interface (`SCR-PUB-03`)** with `200ms` debounced keyword input, domain/tag filters, `"Highlights Only"` switch, removable active filter chips, `"Clear All Filters"` empty-state recovery, and mobile filter `Sheet`.
  5. Build **Project Detail Page (`SCR-PUB-02`)** with sanitized screenshot carousel + zoom Lightbox, 4-section case study, Author & Verified Digital Showcase Badge card, one-click `"Copy Project Link"` + `"Copy Ready-to-Share Social Post"`, Related Projects row, and branded `404` recovery view for unpublished slugs.
- **Task Checklist:**
  - [x] Implement `GalleryService` and `/api/v1/gallery/*` endpoints with strict `PUBLISHED`-only predicate and `ANONYMIZED_ORG` masking. *(Verified zero leaks via `pytest` and live browser run.)*
  - [x] Build `SCR-PUB-01` Gallery Landing Page, Featured Highlights strip, and Course Category tabs. *(Verified live Featured Highlights & gallery grid rendering.)*
  - [x] Build `SCR-PUB-03` URL-synchronized Search & Multi-Facet Filter toolbar + mobile filter drawer. *(Verified debounced keyword search, domain/tag/course/highlight filters & Clear All recovery.)*
  - [x] Build `SCR-PUB-02` Project Detail Page with Sanitized Lightbox, Digital Badge card, Social Copy actions, and Related Projects loop. *(Verified `/showcase/[slug]` live rendering, sanitized image, badge card, and `ANONYMIZED_ORG` masking.)*
- **Expected Output:** Fast (`< 300 ms`), responsive, zero-leak Public Showcase hub (*"Góc sản phẩm học viên"*).
- **Acceptance Criteria:**
  - Querying `/gallery/projects` or `/gallery/projects/{slug}` never exposes any `DRAFT`, `AI_GENERATED`, `PENDING_REVIEW`, `REVISION_REQUESTED`, `APPROVED`, `REJECTED`, or `UNPUBLISHED` project (`404` on direct slug request).
  - `ANONYMIZED_ORG` projects display zero employer identifiers in UI or network JSON payload.
- **Testing Requirements:** `tests/integration/test_gallery_visibility_api.py` verifying 0 leaks across all 8 seeded states.

---

### Milestone 7: End-to-End Integration

- **Objective:** Populate the complete 10-project synthetic Vietnamese dataset across all 8 workflow states, connect seamless cross-workspace persona transitions, and verify full Docker Compose single-command orchestration (`db` → `backend` migration + seed → `frontend`).
- **Files and Modules Involved:**
  - `backend/app/seed/sample_images.py`, `backend/app/seed/seed_data.py`, `backend/entrypoint.sh`
  - `scripts/reset_demo.py`, `scripts/verify_stack.ps1`
  - `frontend/src/context/persona-context.tsx`, `frontend/src/components/shared/RoleGuardCard.tsx`
  - `docker-compose.yml`
- **Dependencies:** Milestones 3, 4, 5, & 6.
- **Implementation Tasks:**
  1. Finalize `seed_data.py` with the 10 curated synthetic Vietnamese projects (Power BI, Microsoft Fabric, AI & Copilot, Data Analytics) covering all 8 workflow states, realistic audit timelines, active consents, highlighted publications, and intentional open synthetic PII on the `AI_GENERATED` demo draft.
  2. Wire `entrypoint.sh` so `docker compose up --build` waits for PostgreSQL, runs `alembic upgrade head`, generates synthetic dashboard PNGs, executes idempotent `seed_data.py`, and starts `uvicorn`.
  3. Polish cross-persona UX transitions: clicking `"Chia sẻ dự án của bạn"` as `Public Visitor` offers a 1-click persona switch into `Student` and opens `/student/new`; switching persona while viewing an unauthorized route displays `RoleGuardCard` with 1-click navigation to the active persona's home workspace.
  4. Verify internal container networking (`INTERNAL_API_URL` for Next.js server components vs. `NEXT_PUBLIC_API_URL` for browser calls) and image serving across Docker ports.
- **Task Checklist:**
  - [x] Populate all 4 synthetic sample PNGs and curated 100% synthetic Vietnamese demo projects across workflows in `seed_data.py` (`seed_baseline()` + idempotent `seed_demo_projects()`). *(Verified via `test_rev01_seed_demo_projects_is_idempotent_and_populates_all_workspaces` and live browser cold-start run.)*
  - [x] Implement `--reset` and `--baseline-only` CLI flags on `seed_data.py` for instant interview demo resets.
  - [ ] Finalize `backend/entrypoint.sh` and verify cold-start `docker compose up --build` from clean volumes. *(Files finalized and offline PostgreSQL DDL verified via `alembic upgrade head --sql`; live `docker compose up --build` pending a Docker-enabled host.)*
  - [x] Verify cross-workspace persona switching, authorized image rendering, and Canvas redaction upload end-to-end. *(Verified against live local FastAPI + Next.js servers.)*
- **Expected Output:** Zero-configuration full-stack application booting cleanly via `docker compose up --build` into a rich, demo-ready Vietnamese dataset.
- **Acceptance Criteria:**
  - Cold start from empty Docker volumes succeeds on first run with `0` manual commands.
  - All 6 user journeys from `docs/USER_FLOWS.md` run seamlessly in the browser across persona switches.
- **Testing Requirements:** Execute `tests/e2e/test_full_demo_journey.py` and `scripts/verify_stack.ps1` against the live Docker stack.

---

### Milestone 8: Testing and Final Polish

- **Objective:** Execute the complete 4-layer automated test suite, audit responsive layout & accessibility across all 15 screens, verify zero console/server errors, and finalize `README.md` with setup, architecture overview, and the 4-minute interview demo runbook.
- **Files and Modules Involved:**
  - `tests/conftest.py`, `tests/unit/*.py`, `tests/integration/*.py`, `tests/e2e/test_full_demo_journey.py`
  - `frontend/src/**` (accessibility, responsive & empty/error-state polish)
  - `README.md`
- **Dependencies:** Milestone 7.
- **Implementation Tasks:**
  1. Complete and run all unit, integration, governance-invariant, and E2E test suites under `tests/`, verifying 100% pass rate across every scenario in `docs/ACCEPTANCE_CRITERIA.md`.
  2. Run `tsc --noEmit`, `next lint`, and `next build` on `frontend/` and `ruff` / code hygiene checks on `backend/`.
  3. Audit all 15 screens across desktop (`1280px`), tablet (`768px`), and mobile (`375px`) viewports for WCAG AA contrast, keyboard dialog focus traps, Vietnamese typography rendering, and zero dead ends.
  4. Update `README.md` with project overview, quick-start `docker compose up --build` instructions, demo persona credentials table, test execution commands, and the 4-minute interview walkthrough script.
- **Task Checklist:**
  - [x] Run full `pytest tests/` suite (unit + integration + governance invariants + Step 11 regressions) — **74/74 passed**, `ruff` **0 errors**.
  - [x] Run `npm run typecheck`, `npm run lint`, and `npm run build` in `frontend/` — **0 warnings, 0 errors** across all 14 routes.
  - [x] Perform responsive (`1280x800` & `375x812`), broken-image fallback (`SafeImage`), and zero-dead-end UX audit in live browser.
  - [x] Verify privacy-safe logging (zero raw PII excerpts logged; post-mask `matched_excerpt` redacted; accurate `actor_role` propagated).
  - [x] Update `README.md`, `docs/E2E_TEST_REPORT.md`, `docs/BUG_REPORT.md`, and `docs/INDEPENDENT_REVIEW.md`.
- **Expected Output:** Fully tested, polished, self-documented technical assessment prototype ready for live interview presentation and repository submission.
- **Acceptance Criteria:**
  - 100% of unit, integration, invariant, and E2E tests pass deterministically offline.
  - Zero unhandled exceptions, zero broken links/dead-end screens, and clean single-command Docker startup.
- **Testing Requirements:** Full regression run (`pytest` + `next build` + clean `docker compose down -v` → `docker compose up --build` → `test_full_demo_journey.py`).
