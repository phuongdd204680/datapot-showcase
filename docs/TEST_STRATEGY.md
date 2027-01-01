# Test Strategy — Datapot Showcase

- **Document ID:** `TEST-DATAPOT-SHOWCASE-05` (revised for final submission, 2026-12-31)
- **Scope:** What is actually tested in this repository, how to run it, and what is *not* covered.
- **Results:** See [E2E_TEST_REPORT.md](E2E_TEST_REPORT.md). Gaps: see [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md).

---

## 1. Testing Philosophy

The prototype's value rests on a few business invariants — **privacy guardrails, explicit student consent, admin-gated publication, and deterministic (simulated) AI output**. Tests therefore focus on those invariants rather than UI snapshots:

1. **Pure domain logic first.** The simulator (title/content generation, privacy scanner, masker, quality scorer) and the submission state machine are pure Python and are unit-tested without a database or network.
2. **Governance invariants at the HTTP + DB level.** FastAPI `TestClient` integration tests prove that invalid transitions, role escalation, unconsented publication, and leaks of unpublished projects are rejected.
3. **Build-level verification for the frontend.** TypeScript strict typecheck, ESLint, and a production `next build`.
4. **Live walkthroughs** of the demo flow against running servers (manual browser run + scripted HTTP run) — recorded in the E2E report, not committed as an automated suite.

---

## 2. Verification Layers (as implemented)

```mermaid
flowchart TB
    L4["Layer 4: Live demo walkthrough (manual browser + scripted HTTP, not committed as CI)"]
    L3["Layer 3: Frontend typecheck, lint, production build (frontend/)"]
    L2["Layer 2: API & governance integration tests (tests/integration/, 15 tests)"]
    L1["Layer 1: Pure unit tests (tests/unit/, 59 tests incl. parametrized cases)"]
    L1 --> L2 --> L3 --> L4
```

### Layer 1 — Unit tests (`tests/unit/`, 59 test cases)

| File | What it verifies |
| :--- | :--- |
| `test_state_machine.py` | All valid transitions `T01`–`T15` succeed; invalid `(state, command, role)` combinations raise the exact `DomainError` (parametrized). |
| `test_privacy_scanner.py` | Detection of emails, phones, API keys/passwords, company names, customer info; `OPEN` vs `CORPORATE` severity difference for company/finance data; clean text → `LOW` risk. |
| `test_data_masker.py` | "Mask all" replaces every sensitive span with Vietnamese placeholders and preserves the original raw notes. |
| `test_content_and_title_sim.py` | Generation for all course tracks; byte-identical output for identical input (determinism) with `simulation` metadata; no unstated numbers are introduced. |
| `test_quality_scorer.py` | Weak/unmasked input scores low with targeted suggestions; complete sanitized input reaches the "showcase ready" band. |
| `test_storage_validation.py` | Valid images accepted with EXIF stripped; `.pbix/.xlsx/.csv/.svg` rejected; renamed non-images rejected; oversized files → `413`; path traversal rejected. |
| `test_health_and_errors.py` | Health endpoint + `X-Request-ID`; uniform error envelope; `/health/db` returns `503` when `DATABASE_URL` is missing; structured logger redacts sensitive fields. |

### Layer 2 — Integration tests (`tests/integration/`, 15 tests)

| File | Tests |
| :--- | :--- |
| `test_e2e_scenarios.py` (7) | Scenario 1 successful publication; Scenario 2 sensitive data detection, masking & admin inspection; Scenario 3 revision; Scenario 4 rejection; Scenario 5 authorization & workflow integrity; Scenario 6 invalid input/missing images/error envelopes; Scenario 6 DB persistence across app restarts. |
| `test_workflow_and_governance_api.py` (4) | Full corporate workflow (revision → publish → reward → consent withdrawal); rejected is terminal with 0 points; authorization & strict schema validation; atomic approve-and-publish, queue, stats & audit history. |
| `test_remediation_regressions.py` (4) | File authorization lifecycle & orphaned-file cleanup; production kill-switch for demo auth; bullet normalization & post-mask excerpt redaction; idempotent demo seeding. |

**Test database:** integration tests run on **SQLite** (`sqlite+pysqlite:///:memory:` with foreign keys enabled, see `tests/conftest.py`), plus a file-based SQLite DB for the restart-persistence test. They have **not** been run against PostgreSQL 16.

### Layer 3 — Frontend (`frontend/`)

- `npm run typecheck` → `tsc --noEmit` (strict mode)
- `npm run lint` → `next lint`
- `npm run build` → production build of all App Router routes

There are **no frontend unit tests and no committed Playwright/Cypress suite**.

### Layer 4 — Live walkthrough

- Manual browser walkthrough against FastAPI `:8000` + Next.js `:3000` (recorded in the E2E report, earlier session).
- Scripted HTTP walkthrough of the corporate "mask → consent → approve → publish → public gallery" flow (27 checks) executed during final submission review; the script is not committed to the repository.

---

## 3. How to Run

```powershell
# Backend tests + lint (from backend/, venv active)
pytest ../tests -q
ruff check app ../tests

# Offline PostgreSQL DDL generation (no DB needed)
alembic upgrade head --sql

# Frontend (from frontend/)
npm run typecheck
npm run lint
npm run build
```

---

## 4. Synthetic Seed Data (as implemented)

All seed data is **synthetic**. Source: `backend/app/seed/seed_data.py` and `backend/app/seed/sample_images.py`.

- **4 courses:** `POWER_BI`, `FABRIC`, `AI_COPILOT`, `DATA_ANALYTICS` (each with a digital badge definition).
- **5 synthetic student profiles:** `student-open-01` (Nguyễn Minh Anh, open cohort), `student-corp-01` (Trần Hoàng Nam, corporate cohort), and 3 alumni (Phạm Gia Huy, Đỗ Thảo Vy, Vũ Quang Minh). Only the first two are selectable in the Persona Switcher.
- **1 admin persona:** `admin-mod-01` (Lê Thu Hà) — defined in code, not a DB row.
- **4 generated PNG screenshots** (Pillow): `sample_pbi_retail.png`, `sample_pbi_corp_unmasked.png`, `sample_fabric_lakehouse.png`, `sample_ai_copilot.png`.
- **6 curated demo projects:**

| # | Seeded status | Purpose |
| :---: | :--- | :--- |
| 1 | `PUBLISHED` (highlighted) | Open-cohort Power BI retail showcase |
| 2 | `PUBLISHED` (highlighted) | Corporate Fabric lakehouse with `ANONYMIZED_ORG` attribution |
| 3 | `PUBLISHED` | AI & Copilot policy Q&A assistant |
| 4 | `PENDING_REVIEW` | Ready in the admin moderation queue |
| 5 | `REVISION_REQUESTED` | Shows moderator feedback on the student dashboard |
| 6 | `AI_GENERATED` (synthetic PII) | Ready for the one-click "Mask All" demo |

- **Idempotency & reset:** demo projects are seeded only when no project exists. `python -m app.seed.seed_data --reset` clears all tables and restores the baseline. `--baseline-only` skips the demo projects.
