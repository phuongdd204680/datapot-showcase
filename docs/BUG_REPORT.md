# Bug Report — Datapot Showcase (Step 09 E2E Integration & Testing)

- **Report Date:** 2026-12-31
- **Test Scope:** Full-stack E2E integration testing across Student Portal, Simulated AI Engine, Admin Dashboard, Public Showcase, RBAC/Workflow Governance, and Responsive UI (`Scenarios 1–6`).
- **Severity Policy:** All **Critical** and **High** severity issues discovered during testing were fixed and re-verified before sign-off.

---

## Summary Table

| Bug ID | Severity | Component | Summary | Status |
| :--- | :---: | :--- | :--- | :---: |
| `BUG-01` | **High** | Backend (`privacy_scanner.py`) | Space-separated API key / secret labels (e.g., `api key: ...`, `access token: ...`) bypassed `CORP_SECRET` privacy detection | **Fixed & Verified** |
| `BUG-02` | **High** | Frontend (7 UI views) | Missing/broken image files (HTTP 404) rendered raw broken-image browser icons with no `onError` fallback UI | **Fixed & Verified** |
| `BUG-03` | **High** | Frontend (`ProjectIntakeForm.tsx`) | Switching between student personas (`student-open-01` ↔ `student-corp-01`) on `/student/new` after uploading an image retained stale `projectId`, causing `403 FORBIDDEN_NOT_OWNER` | **Fixed & Verified** |
| `BUG-04` | **High** | Frontend (`GlobalNavbar.tsx`, `PersonaSwitcher.tsx`, `student/page.tsx`, `admin/submissions/[id]/page.tsx`) | Mobile viewport (`375x812`) exhibited horizontal overflow (`scrollWidth = 418px–627px > 375px`) due to fixed `220px` persona combobox and missing `min-w-0` on CSS Grid table containers | **Fixed & Verified** |
| `BUG-05` | **Medium** | Frontend (`admin/submissions/[id]/page.tsx`) | Admin Submission Inspector ignored `?tab=privacy` query parameter specified in `docs/SCREEN_INVENTORY.md` (`SCR-ADM-04`) | **Fixed & Verified** |
| `BUG-06` | **Medium** | Infrastructure / Environment | Docker Engine & PostgreSQL 16 are not installed on the current Windows test host (`docker` CLI unavailable), preventing live `docker compose up --build` execution on this machine | **Open (Environment Limitation)** |
| `BUG-07` | **Low** | Backend (`seed_data.py`) | `seed_baseline()` seeds courses, demo student personas, and 4 synthetic sample PNGs, but does not pre-seed the 10 curated sample projects across all 8 workflow states described in `docs/TEST_STRATEGY.md` | **Open (Deferred — Preserves Test Baseline)** |
| `BUG-08` | **Low** | Backend (`logging.py` / `security.py`) | Structured request logs emitted `"actor_role": "PUBLIC"` for sync FastAPI routes because `contextvars` updates inside AnyIO threadpool workers do not propagate back to the outer async HTTP middleware | **Open (Observability Only)** |

---

## Detailed Bug Entries

### `BUG-01` — Space-Separated API Key / Secret Labels Bypassed Privacy Scanner (`High` — **Fixed**)
- **Affected File:** [privacy_scanner.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/simulator/privacy_scanner.py)
- **Reproduction Steps:**
  1. Create a submission containing synthetic text `"api key: demo-secret-key-987654"` (space between `api` and `key`, without an `sk-` prefix).
  2. Call `POST /api/v1/submissions/{id}/simulate-ai`.
- **Observed Result:** `_SECRET_RE` only matched `api_key`, `api-key`, or `apikey` (`[_\-]?`), failing to flag `"api key: demo-secret-key-987654"` as `CORP_SECRET` (`CRITICAL`).
- **Expected Result:** Space-separated secret labels (`api key`, `access token`, `auth token`, `secret key`, `client secret`) must be detected as `CORP_SECRET` (`CRITICAL`) and masked deterministically.
- **Resolution:** Updated `_SECRET_RE` to allow optional whitespace (`[\s_\-]?`). Verified by `test_scenario_2_sensitive_data_detection_masking_and_admin_inspection` in [test_e2e_scenarios.py](file:///f:/lungtung/datapot/datapot-showcase/tests/integration/test_e2e_scenarios.py).

---

### `BUG-02` — Missing or Broken Screenshot Images Lack Graceful UI Fallback (`High` — **Fixed**)
- **Affected Files:**
  - [ProjectGalleryCard.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/components/showcase/ProjectGalleryCard.tsx)
  - [showcase/[slug]/page.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/app/showcase/[slug]/page.tsx)
  - [ScreenshotLightbox.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/components/shared/ScreenshotLightbox.tsx)
  - [ProjectIntakeForm.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/components/student/ProjectIntakeForm.tsx)
  - [student/submissions/[id]/edit/page.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/app/student/submissions/[id]/edit/page.tsx)
  - [student/submissions/[id]/page.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/app/student/submissions/[id]/page.tsx)
  - [admin/submissions/[id]/page.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/app/admin/submissions/[id]/page.tsx)
- **Observed Result:** Raw `<img>` elements had no `onError` fallback handler; if an image file was missing or returned HTTP `404` from `/api/v1/files/{filename}`, the browser rendered a broken image icon.
- **Resolution:** Created [SafeImage.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/components/shared/SafeImage.tsx) with `onError` state and an accessible `ImageOff` fallback placeholder, and replaced raw `<img>` tags across all 7 UI views. Verified via `npm run typecheck`, `npm run lint`, and `npm run build`.

---

### `BUG-03` — Stale `projectId` Across Student Persona Switch on `/student/new` (`High` — **Fixed**)
- **Affected File:** [ProjectIntakeForm.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/components/student/ProjectIntakeForm.tsx)
- **Reproduction Steps:**
  1. Open `/student/new` as `student-open-01` and attach a sample screenshot (which persists a new `DRAFT` project and stores `projectId` in component state).
  2. Switch Demo Persona to `student-corp-01` while remaining on `/student/new`.
  3. Click `"Save as Draft"` or `"Generate Showcase Draft with Simulated AI"`.
- **Observed Result:** Component attempted `PATCH /api/v1/projects/{student-open-01-project-id}` under `X-Demo-Persona: student-corp-01`, failing with `403 FORBIDDEN_NOT_OWNER`.
- **Resolution:** Reset `projectId`, `submissionId`, `screenshots`, and `uploadError` whenever `personaKey` changes on a new intake form (`!existingSubmission`).

---

### `BUG-04` — Mobile Viewport (`375x812`) Horizontal Overflow in Header & Grid Tables (`High` — **Fixed**)
- **Affected Files:**
  - [PersonaSwitcher.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/components/shared/PersonaSwitcher.tsx)
  - [GlobalNavbar.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/components/shared/GlobalNavbar.tsx)
  - [student/page.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/app/student/page.tsx)
  - [admin/submissions/[id]/page.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/app/admin/submissions/[id]/page.tsx)
- **Observed Result (Live Browser QA at `375x812`):**
  - On `http://localhost:3000`, `PersonaSwitcher` (`w-[220px]`) overflowed the right edge (`right=418.3px > 375px`), clipping the dropdown chevron.
  - On `/student`, CSS Grid columns lacked `min-w-0`, allowing the `Submission History` table to push page width to `627.5px > 375px`.
- **Resolution:** Made `PersonaSwitcher` responsive (`w-[155px] max-w-[46vw] sm:w-[270px] sm:max-w-none`), tightened mobile header padding/gaps in `GlobalNavbar`, and added `min-w-0` to CSS Grid columns housing `<Table>` components so tables scroll cleanly inside their container.

---

### `BUG-05` — Admin Inspector Ignored `?tab=privacy` Deep-Link (`Medium` — **Fixed**)
- **Affected File:** [admin/submissions/[id]/page.tsx](file:///f:/lungtung/datapot/datapot-showcase/frontend/src/app/admin/submissions/[id]/page.tsx)
- **Observed Result:** Navigating to `/admin/submissions/[id]?tab=privacy` (`SCR-ADM-04`) always opened the `"preview"` tab instead of `"privacy"`.
- **Resolution:** Read `searchParams.get("tab")` via `useSearchParams()` and initialize `<Tabs defaultValue={initialTab}>`.

---

### `BUG-06` — Docker Compose Startup Blocked on Current Host (`Medium` — **Environment Limitation**)
- **Affected Files:** [docker-compose.yml](file:///f:/lungtung/datapot/datapot-showcase/docker-compose.yml), [backend/Dockerfile](file:///f:/lungtung/datapot/datapot-showcase/backend/Dockerfile), [frontend/Dockerfile](file:///f:/lungtung/datapot/datapot-showcase/frontend/Dockerfile)
- **Observed Result:** Executing `docker --version` and `docker compose version` failed with `The term 'docker' is not recognized`, and no local PostgreSQL service is installed on this Windows host.
- **Verification Performed Instead:**
  - Verified `docker-compose.yml`, `backend/Dockerfile`, `backend/entrypoint.sh`, and `frontend/Dockerfile` configuration alignment.
  - Verified offline PostgreSQL DDL generation via `alembic upgrade head --sql` (203 lines of Neon-compatible PostgreSQL DDL generated cleanly with exit code `0`).
  - Executed full live FastAPI (`:8000`) + Next.js (`:3000`) stack locally backed by a persistent SQLite file database for live browser E2E testing.
- **Recommended Action:** Run `Copy-Item .env.example .env; docker compose up --build` on a host with Docker Desktop installed to execute the container startup verification.

---

### `BUG-07` — Baseline Seeder Does Not Pre-Seed 10 Curated Demo Projects (`Low` — **Open**)
- **Affected File:** [seed_data.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/seed/seed_data.py)
- **Observed Result:** `seed_baseline()` seeds the 4 courses, 5 synthetic student personas, and 4 synthetic dashboard PNG samples, leaving 0 initial projects in the database until created via UI/API.
- **Reason Left Open:** Existing integration tests (`test_workflow_and_governance_api.py`) explicitly assert `gallery_before.json()["total"] == 0` and `mine["total"] == 1` against `seed_baseline()`. Adding a separate `--with-demo-projects` flag in a future milestone would satisfy live-demo convenience without breaking isolated test fixtures.

---

### `BUG-08` — Sync Route `actor_role` ContextVar Not Reflected in Outer HTTP Log (`Low` — **Open**)
- **Affected Files:** [main.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/main.py), [security.py](file:///f:/lungtung/datapot/datapot-showcase/backend/app/core/security.py)
- **Observed Result:** Structured JSON logs emitted `"actor_persona": "student-corp-01"` accurately, but `"actor_role"` remained `"PUBLIC"` on sync route handlers due to AnyIO threadpool context copying.
- **Impact:** Observability only; server-side RBAC authorization (`ActorContext`) is unaffected and strictly enforced on every endpoint.
