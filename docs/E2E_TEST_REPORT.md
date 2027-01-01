# End-to-End Integration & Testing Report — Datapot Showcase

- **Report Date:** 2026-12-31
- **Environment:** Windows Host (`Python 3.12.1`, `pytest 8.3.4`, `Node.js / Next.js 14.2.18`, `SQLAlchemy 2.0`, `Alembic`)
- **Companion Report:** [BUG_REPORT.md](file:///f:/lungtung/datapot/datapot-showcase/docs/BUG_REPORT.md)
- **Automated Integration Suite:** [tests/integration/test_e2e_scenarios.py](file:///f:/lungtung/datapot/datapot-showcase/tests/integration/test_e2e_scenarios.py) & [tests/integration/test_workflow_and_governance_api.py](file:///f:/lungtung/datapot/datapot-showcase/tests/integration/test_workflow_and_governance_api.py)

---

## 0. Final Submission Re-Verification (2026-12-31, Step 12)

Re-executed on the same Windows host immediately before packaging the submission. Only results actually observed are listed.

| Check | Command / Method | Result |
| :--- | :--- | :---: |
| Backend unit + integration tests | `pytest ../tests -q` (from `backend/`, Python 3.12.1 venv) | **PASS — 74 passed** (1 third-party deprecation warning) |
| Backend lint | `ruff check app ../tests` | **PASS — All checks passed** |
| Frontend typecheck | `npx tsc --noEmit` | **PASS — exit 0** |
| Frontend lint | `npm run lint` | **PASS — "No ESLint warnings or errors"** |
| Frontend production build | `npm run build` | **PASS — exit 0, 14 app routes built** |
| Live HTTP walkthrough (scripted) | Backend started locally against a **file-based SQLite** DB (tables via SQLAlchemy `create_all`, then the real seeder), 27 HTTP checks against `http://127.0.0.1:8000/api/v1` | **PASS — 27 / 27** |
| Live browser UI walkthrough | Browser agent re-run | **NOT RE-RUN** — tool quota exhausted during this session; the earlier browser run (sections 1–2 below) is the latest UI evidence |
| Docker Compose startup | `docker compose up --build` | **NOT EXECUTED** — Docker is not installed on this host (`docker` command not found) |

**Scripted live walkthrough — checks performed (all passed):**
1. `GET /health` and `GET /health/db` return `200`.
2. `GET /auth/personas` lists exactly 4 personas; `GET /auth/me` succeeds for each; unknown persona → `401`.
3. Seeded public gallery shows 3 published projects.
4. Corporate student (`student-corp-01`) creates an `AI_COPILOT` project containing a synthetic email, phone, fake API key and company name; uploads a PNG.
5. `POST /simulate-ai` → `AI_GENERATED`, `simulation_metadata = {"simulation": true, "engine": "rule-based", "version": "1.0"}`, 3 title candidates.
6. Privacy report: 4 `CRITICAL` findings (`PII_EMAIL`, `PII_PHONE`, `CORP_SECRET`, `CORP_NAME`); consent blocked (`422 UNRESOLVED_CRITICAL_PRIVACY_FINDINGS`).
7. `POST /privacy/mask` (`ALL`) → 4 masked, 0 open critical; proposed public content no longer contains the email, phone, or key.
8. Consent with matching content hash → `PENDING_REVIEW`; student calling admin approve → `403`.
9. Admin queue contains the submission; admin approve → `APPROVED`; publish (highlighted) → `PUBLISHED`.
10. Public gallery count 3 → 4; public detail page by slug returns `200` and contains none of the raw secrets or raw-note fields.

> Note: the live walkthrough used SQLite, not PostgreSQL 16. The scratch launcher and HTTP script were used for verification only and are not part of the repository.

---

## 1. Executive Summary (earlier verification run)

| Verification Track | Result | Evidence |
| :--- | :---: | :--- |
| **Backend Unit & Integration Tests (`pytest ../tests`)** | **PASS (74 / 74)** | 59 unit tests + 15 API/E2E/regression integration tests passed in `9.58s`; `ruff check app ../tests` passed (`0` errors) |
| **Frontend Typecheck, Lint & Production Build** | **PASS** | `tsc --noEmit` (`0` errors), `next lint` (`0` warnings/errors), `next build` (all 14 routes compiled cleanly) |
| **Live Browser E2E UI & Responsive Verification** | **PASS** | Full live run against seeded FastAPI (`:8000`) + Next.js (`:3000`) covering cold-start showcase (3 → 4 published), 1-click masking, `?tab=privacy` deep-link, approve & publish, and `375x812` mobile responsiveness (`0` console errors) |
| **Alembic PostgreSQL DDL Generation (`--sql`)** | **PASS** | `alembic upgrade head --sql` generated 203 lines of Neon-compatible PostgreSQL DDL (`0001_initial_schema`) cleanly |
| **Docker Compose Startup (`docker compose up --build`)** | **BLOCKED (Host Env)** | `docker` CLI / Docker Desktop is not installed on this Windows host; container build/startup could not be executed locally |

---

## 2. Scenario-by-Scenario Test Matrix

### Test Scenario 1 — Successful Publication (`PASS`)
- **Automated Integration Test:** `test_scenario_1_successful_publication_end_to_end` — **PASSED**
- **Live Browser UI Verification:** Executed full 16-step journey against `http://localhost:3000` + `http://localhost:8000` — **PASSED**
- **Verified Checkpoints:**
  1. Opened Student Portal (`/student` → `/student/new`) and created a Power BI project (`POWER_BI`) with 3 guided note fields.
  2. Uploaded a valid PNG demo image (multipart PNG in API test; synthetic sample screenshot in live browser) and verified serving via `/api/v1/files/{filename}` with `X-Content-Type-Options: nosniff`.
  3. Executed Simulated AI processing (`/processing` → `POST /simulate-ai`) — deterministic offline engine (`rule-based v1.0`) completed all 4 steps.
  4. Verified 3 title candidates, 4-part case study (`executive_summary`, `challenge_section`, `solution_section`, `insights_section`), and `social_caption`.
  5. Verified privacy findings & quality rubric score (`0` CRITICAL on clean synthetic input; `4` CRITICAL on corporate demo notes).
  6. Edited generated title/content (`PATCH /content`), recomputing `content_hash` and quality score.
  7. Confirmed all 3 Student Consent checkboxes and submitted for moderation (`POST /approve-content`) → `PENDING_REVIEW` (`Consent v1`).
  8. Switched to Admin Dashboard (`/admin`, `/admin/queue`, `/admin/submissions/[id]`), reviewed submission + privacy findings audit tab.
  9. Approved submission (`POST /approve` → `APPROVED`) and published with Highlight enabled (`POST /publish` → `PUBLISHED`, `+100` points + Digital Badge awarded).
  10. Switched to Public Visitor (`/` and `/showcase/[slug]`) and verified the published project appeared in Featured Highlights and Public Gallery with rendered screenshot and zero raw-note or employer leakage.

---

### Test Scenario 2 — Sensitive Data Detection (`PASS`)
- **Automated Integration Test:** `test_scenario_2_sensitive_data_detection_masking_and_admin_inspection` — **PASSED** *(after fixing `BUG-01`)*
- **Live Browser UI Verification:** Verified on `/student/submissions/[id]/edit` and `/admin/submissions/[id]` — **PASSED**
- **Verified Synthetic Inputs:**
  - Demo email (`demo.learner@acme-corp.vn`, `nam.tran@saoviet.vn`) → `PII_EMAIL` (`CRITICAL`)
  - Demo phone (`0987654321`, `0912345678`) → `PII_PHONE` (`CRITICAL`)
  - Fake API key (`api key: demo-secret-key-987654`, plus `sk-...` in unit tests) → `CORP_SECRET` (`CRITICAL`)
  - Fake company info (`Công ty TNHH Sao Việt`, `48.5 tỷ VNĐ`) → `CORP_NAME` / `CORP_FINANCE` (`CRITICAL` in corporate context)
- **Verified Invariants:**
  - All sensitive tokens detected and flagged; consent submission blocked (`422 UNRESOLVED_CRITICAL_PRIVACY_FINDINGS` / disabled UI button) until resolved.
  - One-click `"Mask All Sensitive Data"` replaced sensitive spans in proposed public content with Vietnamese placeholders and boosted quality score (`85 → 100/100` in live UI).
  - Original submission raw notes (`raw_problem_note`, `raw_approach_note`, `raw_insights_note`) remained preserved untouched.
  - Admin Moderation Inspector (`Privacy Findings & Audit` tab) displayed all resolved `MASKED` findings for compliance verification.

---

### Test Scenario 3 — Revision Workflow (`PASS`)
- **Automated Integration Tests:**
  - `test_scenario_3_revision_workflow` — **PASSED**
  - `test_full_corporate_workflow_revision_publish_reward_and_consent_withdrawal` — **PASSED**
- **Verified Checkpoints:**
  1. Student submitted project (`Consent v1` → `PENDING_REVIEW`).
  2. Admin requested revision with structured category + feedback note (`POST /request-revision` → `REVISION_REQUESTED`, `revision_number = 2`, prior consent deactivated).
  3. Student edited content (`PATCH /content` unlocked in `REVISION_REQUESTED`).
  4. Student re-signed consent (`Consent v2` → `PENDING_REVIEW`).
  5. Admin approved (`APPROVED`).

---

### Test Scenario 4 — Rejection Workflow (`PASS`)
- **Automated Integration Tests:**
  - `test_scenario_4_rejection_workflow` — **PASSED**
  - `test_rejected_submission_is_terminal_and_awards_zero_points` — **PASSED**
- **Verified Checkpoints:**
  1. Student submitted project (`PENDING_REVIEW`).
  2. Admin rejected with mandatory category + ≥ 10-char reason (`short` reason rejected with `422`; valid reason transitioned to `REJECTED`).
  3. Student saw rejection feedback; edits locked (`409`); both `POST /approve` and `POST /publish` (including `approve_and_publish: true`) failed with `409 TERMINAL_REJECTED_STATE`; `0` points awarded; invisible in Public Gallery.

---

### Test Scenario 5 — Authorization and Workflow Integrity (`PASS`)
- **Automated Integration Tests:**
  - `test_scenario_5_authorization_and_workflow_integrity` — **PASSED**
  - `test_authorization_and_strict_schema_validation_rules` — **PASSED**
- **Verified Unauthorized Attempts (All Blocked):**
  - Student accessing/editing/simulating/deleting another student's private submission → `403 FORBIDDEN_NOT_OWNER`.
  - Student calling admin `/approve`, `/request-revision`, `/reject`, `/publish`, or queue endpoints → `403 FORBIDDEN_ADMIN_REQUIRED`.
  - Publishing or approving without student consent (`DRAFT` / `AI_GENERATED`) → `409 STUDENT_CONSENT_SUBMISSION_REQUIRED`; missing consent checkbox → `422`.
  - Publishing without prior admin approval (`PENDING_REVIEW` with `approve_and_publish: false`) → `409 INVALID_STATE_TRANSITION`.
  - Accessing unpublished projects (`DRAFT`, `AI_GENERATED`, `PENDING_REVIEW`, `REVISION_REQUESTED`, `APPROVED`, `REJECTED`, `UNPUBLISHED`) via `/gallery/projects`, `/gallery/highlights`, or `/gallery/projects/{slug}` → `0` items exposed, `404 PROJECT_NOT_PUBLISHED` on direct slug lookup.
  - Admin attempting direct prose edit (`PATCH /submissions/{id}/content`) → `403 ADMIN_CONTENT_EDIT_FORBIDDEN`.
  - Unknown `X-Demo-Persona` → `401 UNKNOWN_DEMO_PERSONA`.

---

### Test Scenario 6 — UI and Reliability (`PASS`)
- **Automated Tests:**
  - `test_scenario_6_invalid_inputs_missing_images_and_error_envelopes` — **PASSED**
  - `test_scenario_6_database_persistence_across_app_restarts` — **PASSED**
- **Live Browser & Static Build Verification:**
  - **Responsive Layout (`375x812` mobile & desktop):** Initial run caught horizontal overflow on `/` and `/student` (`BUG-04`). After fixing `PersonaSwitcher`, `GlobalNavbar`, and adding `min-w-0` to CSS Grid table columns, re-verification confirmed `html`/`body`/`header`/`main` all fit within `360.44px <= 375px`, zero page horizontal scroll, and smooth internal horizontal scrolling for data tables.
  - **Empty States:** Verified clean empty states on `/` (`"Thư viện dự án đang được cập nhật"`) and `/student` (`0` submissions, `"Submit Your First Project"` CTA).
  - **Loading States:** Skeleton loaders and button spinners verified across dashboard, editor, and 4-step AI processing screen.
  - **API Errors & Branded 404:** Navigating to `/showcase/nonexistent-slug-check` rendered `"Project Not Available"` with `"Explore Published Projects"` recovery button; API returned uniform JSON `ErrorEnvelope`.
  - **Invalid Input:** Empty form submission on `/student/new` displayed inline Zod validation messages; blocked `.pbix`/`.xlsx`/`.csv`/`.svg` uploads returned `422 UNSUPPORTED_FILE_TYPE`; invalid UUID returned `422 VALIDATION_ERROR`.
  - **Missing Images:** `GET /api/v1/files/nonexistent_screenshot_12345.png` returned `404 RESOURCE_NOT_FOUND`; frontend `SafeImage` (`BUG-02` fix) renders an accessible fallback placeholder on image load failure.
  - **Database Persistence:** Verified both via automated server-restart persistence test (`tmp_path / "datapot_persist.db"`) and live browser `page.reload()` after `Pending Review` and `Published` state transitions.

---

## 3. Executed Commands Summary

| Command | Directory | Exit Code | Result |
| :--- | :--- | :---: | :--- |
| `pytest ../tests -q` | `backend/` | `0` | **74 passed** (59 unit + 15 integration/regression) |
| `ruff check app ../tests` | `backend/` | `0` | **All checks passed** |
| `alembic upgrade head --sql` | `backend/` | `0` | **203 lines** of PostgreSQL DDL generated |
| `npm run typecheck` (`tsc --noEmit`) | `frontend/` | `0` | **0 errors** |
| `npm run lint` (`next lint`) | `frontend/` | `0` | **0 warnings, 0 errors** |
| `npm run build` (`next build`) | `frontend/` | `0` | **All 14 routes built** |
| `docker --version` / `docker compose version` | workspace | `1` | **Blocked:** Docker CLI not installed on this host |

---

## 4. Remaining Known Limitations

1. **Docker Compose Live Startup Not Executed Locally (`REV-02` / `BUG-06`):** Docker Desktop and PostgreSQL 16 are not installed on this Windows machine. While `docker-compose.yml`, both `Dockerfile`s, `entrypoint.sh`, and `alembic upgrade head --sql` were validated, live `docker compose up --build` and PostgreSQL 16 test execution (`TEST_DATABASE_URL`) must be run on a Docker-enabled host.
2. **No Committed Playwright Runner (`REV-10`):** Browser E2E verification was executed live against running servers (passing all desktop + `375x812` mobile checks), but no standalone Playwright config is committed in `frontend/`.
