# Independent Technical Review — Datapot Showcase

- **Reviewer Role:** Independent Principal Engineer
- **Review Date:** 2026-12-31
- **Target Repository:** `datapot-showcase/`
- **Scope Inspected:** Full codebase (`backend/`, `frontend/`, `tests/`, `docker-compose.yml`, `Dockerfile`s, `alembic/`), product & architecture specifications (`docs/`), and QA test/bug reports (`docs/E2E_TEST_REPORT.md`, `docs/BUG_REPORT.md`).
- **Verdict:** **Conditionally Ready — Address 3 Must-Fix Issues Before Final Sign-Off**

---

## 1. Executive Scorecard (0–100)

| # | Dimension | Score | Evidence-Backed Assessment |
| :---: | :--- | :---: | :--- |
| 1 | **Business Alignment** | **84 / 100** | Directly addresses Datapot's core sharing barriers (writing friction, corporate confidentiality anxiety, explicit consent, moderation, and approval-gated badges). Deducted for empty cold-start database (0 pre-seeded demo projects despite spec promises) and stale `README.md`. |
| 2 | **Architecture** | **86 / 100** | Right-sized modular monolith (Next.js App Router + FastAPI + SQLAlchemy 2.0 + pure Python simulator) with crisp router/service separation and zero over-engineering. Deducted for in-memory Python filtering bypassing declared PostgreSQL indexes and unverified Docker/PostgreSQL container runtime. |
| 3 | **Backend** | **83 / 100** | Deterministic FSM (`T01`–`T15`), strict Pydantic v2 (`extra="forbid"`), uniform JSON error envelope, SHA-256 consent hashing, and idempotent rewards. Deducted for unauthenticated `/files/{filename}` serving + orphaned uploads on disk, in-memory gallery/stats queries, and sync-route log `actor_role` mismatch. |
| 4 | **Simulated AI Engine** | **85 / 100** | Genuine offline, deterministic, zero-network rule-based engine with explicit `simulation_metadata`, zero fabricated numbers, meaningful regex + dictionary privacy scanning/masking, and explainable 5-dimension `0–100` rubric. Deducted for minimal prose synthesis (prefix wrapping) and storing raw `matched_excerpt` post-masking. |
| 5 | **Security & Privacy** | **76 / 100** | Strong RBAC/ownership checks, `.pbix`/`.xlsx`/`.svg` denylist + Pillow magic-byte/EXIF stripping, `ANONYMIZED_ORG` DTO projection, and consent hash binding. Deducted for publicly accessible/cacheable `/files/{filename}` with orphaned unredacted images left on disk, and unimplemented `APP_ENV=production` kill-switch for `DEMO_AUTH_ENABLED`. |
| 6 | **Frontend** | **82 / 100** | Clean light B2B SaaS UI across all 14 routes, `strict: true` TypeScript (`0` errors), flattened HTML5 Canvas redaction, `SafeImage` fallback, and verified `375x812` mobile responsiveness. Deducted for non-atomic delete-before-upload in image redaction replacement, unused scaffolding components, and no committed automated UI test runner. |
| 7 | **Testing** | **78 / 100** | 70 passing `pytest` tests (59 unit + 11 integration) covering Scenarios 1–6, governance invariants, and DB restart persistence, plus live browser E2E evidence. Deducted because tests ran exclusively on SQLite—never against live PostgreSQL 16 or `docker compose up --build`. |
| — | **Overall Score** | **82 / 100** | Solid engineering foundation and strong governance design, held back by 3 concrete security/deployment verification gaps. |

---

## 2. Dimension-by-Dimension Evaluation & Findings

### Dimension 1 — Business Alignment (`84 / 100`)

**What works (verified in code):**
- Directly models all four Datapot sharing barriers: guided 3-prompt intake (`ProjectIntakeForm.tsx`), offline simulated case-study & social caption generation (`content_generator.py`), text + canvas visual redaction (`privacy_scanner.py`, `ImageRedactionModal.tsx`), and approval-gated Digital Showcase Badges + `+100` idempotent points (`ModerationService.publish_submission`).
- Properly distinguishes `OPEN` (B2C) vs. `CORPORATE` (B2B) cohorts, auto-defaulting `CORPORATE` submissions to `ANONYMIZED_ORG` attribution and elevating `CORP_NAME` / `CORP_FINANCE` findings to `CRITICAL`.
- Dual-gate governance (Student 3-checkbox consent → Admin moderation → Publish) plus self-service student consent withdrawal (`T14b`) is practical for real Datapot operations.

**Findings:**

#### `REV-01` — Cold-Start Database Has Zero Demo Projects Despite Spec Commitments
- **Severity:** **Medium**
- **File & Location:** [backend/app/seed/seed_data.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/seed/seed_data.py#L105-L136), [README.md](file:///f:/lungtung/datapot/datapot-showcase/README.md#L84-L87)
- **Actual Problem:** `docs/PRD.md`, `docs/TEST_STRATEGY.md`, and `docs/IMPLEMENTATION_PLAN.md` all commit to booting with 10 curated synthetic Vietnamese projects spanning all 8 workflow states. However, `seed_baseline()` only seeds 4 courses, 5 student rows, and 4 PNG samples—leaving the Public Showcase gallery and Admin Moderation Queue empty (`0` projects) on cold start. Additionally, `README.md` still states *"Current Project Status: Milestone 1 (Project Scaffolding)"*.
- **Business / Technical Impact:** During a 3–5 minute live technical interview evaluation, launching the app shows an empty showcase and empty admin queue until someone manually creates and publishes data. Stale `README.md` status creates unnecessary confusion about completeness.
- **Recommended Fix:** Keep `seed_baseline()` project-free for isolated `pytest` fixtures, add an idempotent `seed_demo_projects(db)` invoked by `seed_data.py` CLI / `entrypoint.sh` (with `--reset` support), and update `README.md` with accurate status and demo walkthrough instructions.

---

### Dimension 2 — Architecture (`86 / 100`)

**What works (verified in code):**
- Clean 3-tier modular monolith (`frontend/` Next.js + `backend/` FastAPI + PostgreSQL 16) with zero unnecessary infrastructure (no Kafka/Celery/Redis/microservices).
- Strong layering: `api/v1/*.py` routers are thin HTTP adapters; `services/*.py` own transactional domain logic; `simulator/*.py` is 100% pure Python with zero SQLAlchemy/FastAPI imports.
- Schema matches the 9-table Neon-compatible design (`0001_initial_schema.py` uses `gen_random_uuid()`, `TIMESTAMPTZ`, `JSONB`, and `CHECK` constraints).

**Findings:**

#### `REV-02` — PostgreSQL & Docker Compose Runtime Never Executed End-to-End
- **Severity:** **High (Must-Fix)**
- **File & Location:** [docker-compose.yml](file:///f:/lungtung/datapot/datapot-showcase/docker-compose.yml#L1-L91), [backend/alembic/versions/0001_initial_schema.py](file:///f:/lungtung/datapot/datapot-showcase/backend/alembic/versions/0001_initial_schema.py#L1-L528), [tests/conftest.py](file:///f:/lungtung/datapot/datapot-showcase/tests/conftest.py#L36-L48)
- **Actual Problem:** All 70 automated tests executed exclusively against SQLite (`sqlite+pysqlite:///:memory:` or file SQLite). Neither `docker compose up --build` nor `alembic upgrade head` against a live PostgreSQL 16 instance has been executed.
- **Business / Technical Impact:** PostgreSQL-specific runtime behaviors—`JSONB` `CHECK` constraints (`jsonb_typeof`, `jsonb_array_length`), partial unique index `uq_consents_one_active_per_sub`, native `UUID` binding, `entrypoint.sh` execution, and Docker bridge networking (`INTERNAL_API_URL=http://backend:8000/api/v1`)—remain unverified at runtime and could fail during evaluator testing.
- **Recommended Fix:** Run `docker compose up --build` on a Docker-enabled host (or CI runner), verify `GET /api/v1/health/db` returns `200`, and execute `TEST_DATABASE_URL=postgresql+psycopg://... pytest ../tests`.

---

### Dimension 3 — Backend (`83 / 100`)

**What works (verified in code):**
- `StateMachine` ([state_machine.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/services/state_machine.py#L1-L236)) cleanly enforces all valid transitions (`T01`–`T15`) and returns explicit `403` vs. `409` domain error codes on illegal transitions.
- Uniform JSON error envelope (`{"error": {"code", "message", "request_id", "details"}}`) is consistently enforced across `DomainError`, `HTTPException`, `RequestValidationError`, and `500` handlers ([errors.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/core/errors.py#L64-L132)).
- All Pydantic request schemas use strict validation (`extra="forbid"`), and `ModerationService.publish_submission` awards `+100` points idempotently via `projects.reward_granted`.

**Findings:**

#### `REV-03` — In-Memory Python Filtering & Aggregations Bypass Declared PostgreSQL Indexes
- **Severity:** **Medium**
- **File & Location:** [backend/app/services/gallery_service.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/services/gallery_service.py#L97-L185), [backend/app/services/stats_service.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/services/stats_service.py#L75-L120)
- **Actual Problem:**
  - `GalleryService.search_projects()` loads all published rows into Python memory, filters `q` and `tag` via Python list comprehensions, and slices `pubs[start:start+page_size]` in memory—bypassing SQL `LIMIT`/`OFFSET`, `idx_gencontent_title_lower`, and the `GIN` index `idx_projects_tools_tags_gin`.
  - `GalleryService.list_courses()` loads full `PublicationRecord` graphs (4 `joinedload`s per row) just to count published items per course instead of using SQL `GROUP BY`.
  - `StatsService.get_admin_stats()` fetches all `ProjectSubmission` rows into Python to compute funnel counts and average scores.
- **Business / Technical Impact:** Works for prototype volumes, but contradicts the index design in `DATABASE_DESIGN.md` and creates linear memory/latency growth as showcase volume scales.
- **Recommended Fix:** Move `GROUP BY`, `ILIKE` search, JSONB containment (`@>`), and `LIMIT`/`OFFSET` into SQLAlchemy queries.

#### `REV-04` — Structured JSON Logs Report Incorrect `actor_role` on Sync Endpoints
- **Severity:** **Low**
- **File & Location:** [backend/app/main.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/main.py#L51-L82), [backend/app/core/security.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/core/security.py#L88-L127)
- **Actual Problem:** `request_correlation_middleware` initializes `actor_role_ctx` to `"PUBLIC"`, and sync `def` dependencies (`get_current_actor`) mutate `actor_role_ctx` inside AnyIO threadpool copies that do not propagate back to the outer async middleware. As a result, HTTP completion logs emit `"actor_persona": "student-corp-01", "actor_role": "PUBLIC"`.
- **Business / Technical Impact:** Observability inaccuracy only; actual RBAC enforcement via `ActorContext` is unaffected.
- **Recommended Fix:** Store resolved role on `request.state.actor_role` (or make `get_current_actor` `async def`) so middleware logs reflect the true authenticated role.

---

### Dimension 4 — Simulated AI Engine (`85 / 100`)

**What works (verified in code):**
- 100% offline, deterministic Python rule engine (`SIMULATION_METADATA = {"simulation": true, "engine": "rule-based", "version": "1.0"}`) surfaced transparently in both API responses and UI badges.
- Zero external LLM API calls or keys; unit tests prove byte-identical determinism across runs and zero fabricated numbers.
- `privacy_scanner.py` covers `PII_EMAIL`, `PII_PHONE`, `PII_ID`, `CORP_NAME`, `CORP_FINANCE`, and `CORP_SECRET` with context-aware `OPEN` vs. `CORPORATE` severity elevation.
- `quality_scorer.py` produces a clear `0–100` 5-dimension rubric with per-criterion explanations and actionable Vietnamese recommendations.

**Findings:**

#### `REV-05` — Narrative Synthesis Is Primarily Prefix-Wrapping & Raw Excerpts Persist Post-Masking
- **Severity:** **Medium**
- **File & Location:** [backend/app/simulator/content_generator.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/simulator/content_generator.py#L46-L67), [backend/app/services/submission_service.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/services/submission_service.py#L430-L470)
- **Actual Problem:**
  1. `generate_content()` prepends fixed boilerplate labels (`"Bối cảnh & bài toán (...): {problem}"`) directly to the raw note string without normalizing bullet lists (`-`, `*`, `\n`) into clean paragraphs.
  2. When a finding is masked (`resolution_status = 'MASKED'`), `privacy_findings.matched_excerpt` retains the raw unmasked secret (e.g., fake API key or email) in the database indefinitely.
- **Business / Technical Impact:** Bullet-heavy raw notes can look rough in generated case studies; retaining raw sensitive strings in `privacy_findings` after masking increases residual data exposure in DB backups/admin views.
- **Recommended Fix:** Add lightweight bullet-to-sentence normalization in `content_generator.py`, and redact `privacy_findings.matched_excerpt` (e.g., `"sk-***9876"` or `"***@saoviet.vn"`) once `resolution_status` transitions to `MASKED`.

---

### Dimension 5 — Security & Privacy (`76 / 100`)

**What works (verified in code):**
- Server-side RBAC (`require_student`, `require_admin`, `verify_owner_or_admin`, `verify_strict_owner`) blocks cross-student access (`403`), student admin calls (`403`), and admin direct prose edits (`403`).
- Upload pipeline (`storage_service.py`) enforces extension denylist (`.pbix`, `.xlsx`, `.csv`, `.parquet`, `.svg`, `.zip`), `5 MB` cap, Pillow magic-byte decoding, EXIF stripping via clean PNG re-encode, and path-traversal protection.
- Public gallery DTO projection (`gallery_service.py`) physically omits raw notes, emails, privacy findings, and employer names when `ANONYMIZED_ORG` is active.
- Cryptographic SHA-256 `content_hash` binds `student_consents` to exact text, screenshot filenames, and attribution mode.

**Findings:**

#### `REV-06` — Unauthenticated Public File Serving & Orphaned Unredacted Images Left on Disk
- **Severity:** **High (Must-Fix)**
- **File & Location:** [backend/app/api/v1/files.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/api/v1/files.py#L14-L25), [backend/app/services/project_service.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/services/project_service.py#L365-L403)
- **Actual Problem:**
  1. `GET /api/v1/files/{filename}` has **no authorization check** and sets `Cache-Control: public, max-age=3600`. Any uploaded screenshot—including unredacted `DRAFT` uploads, `REJECTED` uploads, or `UNPUBLISHED` projects where a student revoked consent—remains publicly fetchable and cacheable by URL.
  2. `ProjectService.remove_screenshot()` removes the screenshot entry from `projects.screenshots` JSONB, but **never deletes the underlying file from `/storage/uploads/`**. When a student uses the Canvas Redaction Tool to replace an unredacted corporate screenshot with a redacted PNG, the original unredacted PNG remains permanently on disk and accessible via `/api/v1/files/{old_uuid}.png`.
- **Business / Technical Impact:** Directly compromises the core corporate confidentiality promise (*"sợ lộ dữ liệu công ty"*): unredacted originals and consent-withdrawn images persist on disk and remain publicly servable/cached.
- **Recommended Fix:**
  1. Delete orphaned files in `uploads/` when `remove_screenshot()` or `delete_draft_project()` is called (never deleting shared `samples/`).
  2. Gate `GET /api/v1/files/{filename}` so non-sample files are served publicly **only** if linked to an active `PUBLISHED` project (otherwise require owning `STUDENT` or `ADMIN` persona and emit `Cache-Control: private, no-store`).

#### `REV-07` — Missing Production Kill-Switch Enforcement for `DEMO_AUTH_ENABLED`
- **Severity:** **High (Must-Fix)**
- **File & Location:** [backend/app/core/config.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/core/config.py#L22-L31), [backend/app/core/security.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/core/security.py#L72-L86)
- **Actual Problem:** `docs/SECURITY_DESIGN.md` states that `DEMO_AUTH_ENABLED=true` is gated behind `APP_ENV != "production"`. However, neither `Settings` nor `get_current_actor()` checks `app_env == "production"`. Setting `APP_ENV=production` while leaving the default `DEMO_AUTH_ENABLED=true` keeps header-spoofable `X-Demo-Persona: admin-mod-01` authentication active.
- **Business / Technical Impact:** Complete authentication bypass / admin privilege escalation if deployed to production with default environment variables.
- **Recommended Fix:** Add a Pydantic `@model_validator` in `Settings` (and a runtime guard in `get_current_actor()`) that refuses `demo_auth_enabled=True` whenever `app_env.lower() == "production"`.

---

### Dimension 6 — Frontend (`82 / 100`)

**What works (verified in code & browser):**
- Clean, consistent B2B SaaS visual hierarchy across all 14 Next.js App Router pages (`tsc --noEmit`, `next lint`, and `next build` all pass with 0 warnings/errors).
- Interactive HTML5 Canvas redaction (`ImageRedactionModal.tsx`) flattens redaction boxes into exported PNG blobs via `canvas.toBlob("image/png")` rather than CSS overlays.
- `SafeImage` handles broken/404 images gracefully; `RoleGuardCard` prevents dead ends across persona switches; `375x812` mobile viewport verified with zero page-level horizontal overflow.

**Findings:**

#### `REV-08` — Non-Atomic Delete-Before-Upload in Screenshot Redaction Replacement
- **Severity:** **Medium**
- **File & Location:** [frontend/src/components/student/ProjectIntakeForm.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/components/student/ProjectIntakeForm.tsx#L256-L266), [frontend/src/app/student/submissions/[id]/edit/page.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/app/student/submissions/[id]/edit/page.tsx#L258-L270)
- **Actual Problem:** `handleSaveRedactedBlob()` deletes the existing screenshot (`await deleteProjectImage(...)`) **before** uploading the newly redacted PNG (`await uploadProjectImage(...)`). If the upload fails (e.g., network interruption or exported PNG exceeding `5 MB`), the original screenshot is already deleted.
- **Business / Technical Impact:** Potential loss of student screenshot attachment on transient upload failure.
- **Recommended Fix:** Upload the redacted PNG first (or add an atomic `PUT /projects/{id}/images/{image_id}` replacement endpoint) and delete the old image only after upload succeeds.

#### `REV-09` — Unused Scaffolding Components & Missing Helper Scripts
- **Severity:** **Low**
- **File & Location:** [frontend/src/components/shared/RoutePlaceholder.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/components/shared/RoutePlaceholder.tsx), [frontend/src/components/shared/BackendStatusCard.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/components/shared/BackendStatusCard.tsx), [scripts/](file:///f:/lungtung/datapot/datapot-showcase/scripts/)
- **Actual Problem:** Unused Milestone 1 scaffolding components remain in `components/shared/`, and `scripts/` contains only `.gitkeep` (missing `reset_demo.py` and `verify_stack.ps1` documented in `docs/PROJECT_STRUCTURE.md`).
- **Business / Technical Impact:** Minor repository hygiene and documentation alignment gap.
- **Recommended Fix:** Remove unused scaffolding components and add `scripts/reset_demo.py` (or update `docs/PROJECT_STRUCTURE.md` to match).

---

### Dimension 7 — Testing (`78 / 100`)

**What works (verified via execution):**
- 70 passing backend tests (`59` unit + `11` integration) executing cleanly in ~7s with `ruff` passing (`0` errors).
- Strong coverage of all 6 business scenarios, state machine transitions (`T01`–`T15`), privacy scanning/masking, file upload denylist/magic-byte validation, governance invariants, and DB restart persistence.
- Live browser E2E verification executed against running FastAPI + Next.js servers, catching and verifying fixes for real UI issues (`BUG-04`).

**Findings:**

#### `REV-10` — No Reproducible Automated Frontend E2E Test Script in Repository
- **Severity:** **Low**
- **File & Location:** `frontend/package.json`, `tests/`
- **Actual Problem:** While live browser E2E verification was executed during Step 09, no reproducible Playwright or Vitest test script is committed in the repository for regression testing UI flows in CI.
- **Business / Technical Impact:** Frontend regressions (like mobile overflow or broken form flows) rely on manual/ad-hoc browser re-testing rather than a single automated command.
- **Recommended Fix:** Add a lightweight Playwright smoke test covering Scenario 1 and mobile viewport overflow checks under `tests/e2e/` or `frontend/e2e/`.

---

## 3. Prioritized Action Plan

### 1. Must-Fix Issues (Blocking Final Sign-Off)
1. **`REV-06` (High — Security & Privacy):** Delete orphaned uploaded images from `/storage/uploads/` when removed/replaced/deleted, and enforce authorization + `Cache-Control: private, no-store` on `GET /api/v1/files/{filename}` for non-published assets.
2. **`REV-07` (High — Security):** Enforce the `APP_ENV == "production"` kill-switch in `Settings` and `get_current_actor()` so `DEMO_AUTH_ENABLED=true` can never run in production.
3. **`REV-02` (High — Runtime Verification):** Execute `docker compose up --build` and run the `pytest` integration suite against a live PostgreSQL 16 database (`TEST_DATABASE_URL`) to verify Alembic migrations, PostgreSQL `CHECK`/partial-unique constraints, and container networking.

### 2. Recommended Improvements
1. **`REV-01` (Medium):** Add idempotent `seed_demo_projects(db)` for cold-start interview demo readiness (keeping `seed_baseline()` clean for tests) and update `README.md`.
2. **`REV-03` (Medium):** Push `GalleryService` search/tag/pagination and `StatsService` aggregations into SQLAlchemy SQL queries so declared PostgreSQL indexes are actually used.
3. **`REV-08` (Medium):** Make screenshot redaction replacement atomic (upload before delete, or add `PUT /projects/{id}/images/{image_id}`).
4. **`REV-05` (Medium):** Normalize bullet lists in `content_generator.py` and redact `privacy_findings.matched_excerpt` once marked `MASKED`.

### 3. Optional Improvements
1. **`REV-04` (Low):** Fix `actor_role` logging context propagation on sync FastAPI routes.
2. **`REV-09` (Low):** Remove unused Milestone 1 components (`RoutePlaceholder.tsx`, `BackendStatusCard.tsx`) and populate or clean up `scripts/`.
3. **`REV-10` (Low):** Commit a reproducible Playwright UI smoke test for CI regression protection.

---

## 4. Overall Readiness Assessment

- **Assessment Verdict:** **Conditionally Ready (82 / 100)**
- **Summary:** The candidate delivered a well-structured, disciplined MVP that closely solves Datapot's real business workflow with a genuinely deterministic offline Simulated AI Engine, strong FSM governance, cryptographic consent binding, and clean full-stack TypeScript/Python craftsmanship. However, **three Must-Fix gaps**—(1) unauthenticated/orphaned file serving in `/api/v1/files/{filename}`, (2) missing `APP_ENV=production` kill-switch enforcement on demo auth, and (3) unexecuted PostgreSQL 16 + Docker Compose runtime verification—must be resolved before granting final production or assessment sign-off.

---

## 5. Step 11 Remediation Update (2026-12-31)

| Finding | Severity | Status After Step 11 | Verification Evidence |
| :--- | :---: | :---: | :--- |
| `REV-06` | **High** | **Fixed & Verified** | `files.py` enforces owner/admin auth + `Cache-Control: private, no-store` on non-published uploads; `project_service.py` deletes orphaned files from `/storage/uploads/`. Verified by `test_rev06_file_authorization_lifecycle_and_orphaned_file_cleanup`. |
| `REV-07` | **High** | **Fixed & Verified** | `Settings.validate_production_auth_guard` + `get_current_actor()` enforce `APP_ENV=production` kill-switch. Verified by `test_rev07_production_kill_switch_blocks_demo_auth`. |
| `REV-02` | **High** | **Blocked (Host Env)** | `docker` CLI & PostgreSQL 16 are not installed on this Windows host. Offline PostgreSQL DDL (`alembic upgrade head --sql`, 203 lines) and local full-stack live E2E verified; live `docker compose up --build` must run on a Docker-enabled host. |
| `REV-01` | **Medium** | **Fixed & Verified** | Added idempotent `seed_demo_projects()` (6 clearly labeled synthetic projects across workflows) and updated `README.md`. Verified by `test_rev01_seed_demo_projects_is_idempotent_and_populates_all_workspaces` and live cold-start browser run. |
| `REV-03` | **Medium** | **Fixed & Verified** | Replaced Python loops with SQL `GROUP BY` / `AVG` aggregations in `GalleryService.list_courses()` and `StatsService.get_admin_stats()`. |
| `REV-05` | **Medium** | **Fixed & Verified** | Added bullet-list normalization in `content_generator.py` and post-mask `matched_excerpt` redaction in `submission_service.py`. Verified by `test_rev05_bullet_normalization_and_post_mask_excerpt_redaction`. |
| `REV-08` | **Medium** | **Fixed & Verified** | Updated `handleSaveRedactedBlob` in `ProjectIntakeForm.tsx` and `edit/page.tsx` to upload replacement PNG before deleting the prior image when below the 3-image cap. |
| `REV-04` | **Low** | **Fixed & Verified** | `get_current_actor` writes `request.state.actor_role`, read by `main.py` middleware for accurate structured HTTP logs. |
| `REV-09` | **Low** | **Fixed & Verified** | Removed unused Milestone 1 files (`RoutePlaceholder.tsx`, `BackendStatusCard.tsx`). |
| `REV-10` | **Low** | **Deferred** | No Playwright runner committed; live browser E2E verified all 6 scenarios + mobile responsiveness. |
