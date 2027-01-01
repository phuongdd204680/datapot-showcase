# Project Structure & Engineering Conventions — Datapot Showcase

- **Document ID:** `STRUCT-DATAPOT-SHOWCASE-05`
- **Author Role:** Technical Lead
- **Companion Documents:** `docs/IMPLEMENTATION_PLAN.md`, `docs/TEST_STRATEGY.md`, `docs/ARCHITECTURE.md`

---

## 1. Repository Folder Structure

The project keeps a flat, comprehensible monorepo layout under `datapot-showcase/` with **zero microservices**, **zero message queues**, and **strict separation between HTTP routing, testable domain services, and UI presentation**.

```text
datapot-showcase/
├── assessment/
│   └── Bài khảo sát - Frontier AI Deployment Engineer.pdf
├── docs/                                   # Complete product, architecture, UX & planning specs
│   ├── BUSINESS_ANALYSIS.md
│   ├── PRD.md
│   ├── USER_FLOWS.md
│   ├── USER_STORIES.md
│   ├── ACCEPTANCE_CRITERIA.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE_DESIGN.md
│   ├── API_DESIGN.md
│   ├── SECURITY_DESIGN.md
│   ├── STATE_MACHINE.md
│   ├── DESIGN_SYSTEM.md
│   ├── SCREEN_INVENTORY.md
│   ├── UI_UX_SPECIFICATION.md
│   ├── PROJECT_STRUCTURE.md
│   ├── TEST_STRATEGY.md
│   └── IMPLEMENTATION_PLAN.md
├── backend/                                # Python 3.12 + FastAPI + SQLAlchemy 2.0 Modular Monolith
│   ├── Dockerfile
│   ├── pyproject.toml                      # Dependencies, pytest & ruff configuration
│   ├── requirements.txt                    # Pinned runtime & test dependencies for fast Docker build
│   ├── alembic.ini                         # Alembic migration runner configuration
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   │       └── 0001_initial_schema.py      # Exact 9 Neon-compatible PostgreSQL tables & indexes
│   ├── entrypoint.sh                       # Runs `alembic upgrade head`, idempotent seed, then uvicorn
│   ├── storage/                            # Local persistent raster assets (mounted volume in Docker)
│   │   ├── samples/                        # Programmatically generated synthetic dashboard PNGs
│   │   └── uploads/                        # UUID-named validated & flattened student screenshots
│   └── app/
│       ├── __init__.py
│       ├── main.py                         # FastAPI app factory, CORS, request-ID logging, error handlers
│       ├── core/
│       │   ├── config.py                   # pydantic-settings typed env config
│       │   ├── database.py                 # SQLAlchemy engine (pool_pre_ping=True) & get_db dependency
│       │   ├── enums.py                    # Canonical StrEnums (SubmissionStatus, Role, CourseCode, etc.)
│       │   ├── errors.py                   # DomainError hierarchy & uniform JSON error envelope handler
│       │   ├── logging.py                  # Structured single-line stdout logger & privacy redaction filter
│       │   └── security.py                 # X-Demo-Persona resolver & require_student / require_admin guards
│       ├── models/                         # SQLAlchemy 2.0 Declarative ORM models (9 tables)
│       │   ├── __init__.py                 # Exports Base & all 9 entity models
│       │   ├── course.py                   # courses
│       │   ├── student.py                  # students
│       │   ├── project.py                  # projects
│       │   ├── submission.py               # project_submissions
│       │   ├── generated_content.py        # generated_contents
│       │   ├── privacy_finding.py          # privacy_findings
│       │   ├── student_consent.py          # student_consents
│       │   ├── admin_moderation.py         # admin_moderations
│       │   └── publication_record.py       # publication_records
│       ├── schemas/                        # Pydantic v2 strict Request/Response DTOs (extra="forbid")
│       │   ├── auth.py
│       │   ├── common.py                   # ErrorEnvelope, PaginationMeta
│       │   ├── project.py
│       │   ├── submission.py
│       │   ├── simulator.py
│       │   ├── moderation.py
│       │   ├── gallery.py                  # PublicProjectCardDTO, PublicProjectDetailDTO (zero PII leak)
│       │   └── stats.py
│       ├── services/                       # Pure & DB-backed testable domain logic (zero FastAPI Request objects)
│       │   ├── hashing.py                  # Canonical SHA-256 content_hash computation
│       │   ├── state_machine.py            # Authoritative T01..T15 FSM transition & actor guard engine
│       │   ├── storage_service.py          # Extension denylist, Pillow magic-byte check, EXIF strip, disk IO
│       │   ├── project_service.py          # Project creation, raw draft updates, screenshot management
│       │   ├── submission_service.py       # Content edits, student consent signing, withdrawal/unpublish
│       │   ├── moderation_service.py       # Queue queries, approve, request-revision, reject, publish, rewards
│       │   ├── gallery_service.py          # Strictly PUBLISHED-only queries & ANONYMIZED_ORG projection
│       │   ├── stats_service.py            # Student & Admin funnel/governance KPI calculators
│       │   └── simulator/                  # Module B: 100% deterministic offline Python Simulated AI Engine
│       │       ├── __init__.py
│       │       ├── engine.py               # Facade orchestrating title, story, privacy, mask & quality
│       │       ├── templates.py            # Course- & domain-aware Vietnamese narrative templates
│       │       ├── title_generator.py      # 3-angle deterministic headline generator
│       │       ├── content_generator.py    # Grounded 4-section story + social caption composer
│       │       ├── privacy_scanner.py      # Compiled regex + Vietnamese corporate dictionary detector
│       │       ├── data_masker.py          # Context-preserving placeholder replacement mapper
│       │       └── quality_scorer.py       # 0-100 5-dimension rubric scorer & coaching recommender
│       ├── api/
│       │   └── v1/                         # Thin FastAPI HTTP routers
│       │       ├── router.py               # Aggregates all /api/v1 sub-routers
│       │       ├── health.py
│       │       ├── auth.py
│       │       ├── projects.py
│       │       ├── files.py
│       │       ├── submissions.py
│       │       ├── admin.py
│       │       ├── gallery.py
│       │       └── stats.py
│       └── seed/
│           ├── sample_images.py            # Pillow generator creating 4 synthetic dashboard PNG samples
│           └── seed_data.py                # Idempotent synthetic Vietnamese courses, personas & 10 projects
├── frontend/                               # Next.js (App Router) + TypeScript + Tailwind CSS + shadcn/ui
│   ├── Dockerfile
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.mjs
│   ├── tailwind.config.ts
│   ├── postcss.config.mjs
│   └── src/
│       ├── app/
│       │   ├── globals.css                 # Design system CSS variables & slate/blue/purple tokens
│       │   ├── layout.tsx                  # Root shell: PersonaProvider, GlobalNavbar, Toast viewport
│       │   ├── not-found.tsx               # Zero-dead-end 404 recovery screen
│       │   ├── page.tsx                    # SCR-PUB-01 & SCR-PUB-03: Public Showcase Gallery & Filter Bar
│       │   ├── showcase/
│       │   │   └── [slug]/page.tsx         # SCR-PUB-02: Public Project Detail & Share Page
│       │   ├── student/
│       │   │   ├── page.tsx                # SCR-STU-01: Student Dashboard & Submission History
│       │   │   ├── new/page.tsx            # SCR-STU-02: New Project Submission Form
│       │   │   └── submissions/[id]/
│       │   │       ├── page.tsx            # SCR-STU-06: Submission Status & Lifecycle Receipt Page
│       │   │       ├── intake/page.tsx     # SCR-STU-02 (Resume DRAFT mode)
│       │   │       ├── processing/page.tsx # SCR-STU-03: 4-Step Simulated AI Processing Screen
│       │   │       ├── results/page.tsx    # SCR-STU-04: AI Simulation Diagnostic Results
│       │   │       └── edit/page.tsx       # SCR-STU-05: Student Content Editor & Consent Gate
│       │   └── admin/
│       │       ├── page.tsx                # SCR-ADM-01: Admin Overview & Analytics
│       │       ├── queue/page.tsx          # SCR-ADM-02: Filterable Moderation Queue
│       │       ├── history/page.tsx        # SCR-ADM-06: Global Moderation Audit History
│       │       └── submissions/[id]/
│       │           └── page.tsx            # SCR-ADM-03, SCR-ADM-04, SCR-ADM-05: Inspector, Privacy & Decisions
│       ├── components/
│       │   ├── ui/                         # shadcn/ui primitives (Button, Card, Badge, Dialog, Tabs, Table...)
│       │   ├── shared/                     # GlobalNavbar, PersonaSwitcher, StatusBadge, PrivacyRiskBadge, RoleGuardCard, EmptyStateCard
│       │   ├── student/                    # ProjectIntakeForm, SampleImagePicker, ImageRedactionModal, ContentEditorPane, PrivacySidebar, QualityScoreCard, ConsentGateCard, LifecycleStepper
│       │   ├── admin/                      # AdminSubNav, ModerationQueueTable, RawComparisonPanel, PrivacyFindingsTable, ConsentReceiptCard, DecisionActionPanel, DecisionModals, FunnelAnalyticsCard
│       │   └── showcase/                   # ShowcaseHero, FeaturedHighlightsStrip, CourseCategoryTabs, ShowcaseFilterToolbar, ProjectGalleryCard, ScreenshotCarouselLightbox, AuthorBadgeCard
│       ├── context/
│       │   └── persona-context.tsx         # Manages X-Demo-Persona state + role-aware navigation helpers
│       └── lib/
│           ├── api.ts                      # Typed fetch client attaching X-Demo-Persona & parsing ErrorEnvelope
│           ├── types.ts                    # Shared TypeScript interfaces matching backend Pydantic schemas
│           └── formatters.ts               # Date, Vietnamese badge label, and score band formatters
├── scripts/
│   ├── reset_demo.py                       # Helper trigger to re-seed clean interview demo state
│   └── verify_stack.ps1                    # Local PowerShell smoke check for Windows developers
├── tests/                                  # Complete Backend Unit, API Integration & E2E Smoke Suite
│   ├── conftest.py                         # Isolated test DB session & persona client fixtures
│   ├── unit/
│   │   ├── test_state_machine.py
│   │   ├── test_privacy_scanner.py
│   │   ├── test_data_masker.py
│   │   ├── test_content_and_title_sim.py
│   │   ├── test_quality_scorer.py
│   │   └── test_storage_validation.py
│   ├── integration/
│   │   ├── test_student_flow_api.py
│   │   ├── test_admin_moderation_api.py
│   │   ├── test_gallery_visibility_api.py
│   │   └── test_governance_invariants.py
│   └── e2e/
│       └── test_full_demo_journey.py       # End-to-end closed-loop HTTP journey test
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

---

## 2. Coding Conventions

### 2.1 Backend (Python 3.12 / FastAPI / SQLAlchemy 2.0)
- **Strict Layering:**
  - `api/v1/*.py` routers only parse HTTP parameters, resolve current actor via `Depends(get_current_actor)`, invoke a method in `services/`, and return a typed Pydantic response model. **Zero SQL queries or business conditionals inside routers.**
  - `services/simulator/*.py` modules are **100% pure Python functions/dataclasses** (zero SQLAlchemy session imports!), making every AI simulation, regex scan, masking operation, and quality rubric calculation unit-testable in milliseconds without a database.
  - `services/*_service.py` classes manage transactional workflows (`db.commit()` once at the end of an atomic domain command; `db.rollback()` on any exception).
- **Typing & Enums:** Mandatory Python type hints on all function signatures; all workflow states, roles, course codes, rule codes, and severities use centralized `StrEnum` classes in `app/core/enums.py`.
- **Naming:** `snake_case` for modules, functions, variables, and DB columns; `PascalCase` for SQLAlchemy models and Pydantic schemas (`*Request`, `*Response`, `*DTO` suffixes).

### 2.2 Frontend (Next.js / TypeScript / Tailwind / `shadcn/ui`)
- **Type Safety:** `"strict": true` in `tsconfig.json`; zero `any` types. Every API response type in `src/lib/types.ts` mirrors its backend Pydantic schema 1-to-1.
- **Design System Fidelity:** Use semantic classes and reusable badge/card wrappers (`StatusBadge`, `PrivacyRiskBadge`, `RoleGuardCard`) defined from `docs/DESIGN_SYSTEM.md`—no ad-hoc rainbow gradients or raw unstyled HTML buttons.
- **Resilient Screen States:** Every data-fetching view implements all four explicit UI states: `Loading` (skeleton), `Error` (inline retry banner), `Empty` (guided CTA), and `Success`—with zero dead ends.

---

## 3. Standardized API Error Response Format

All error paths—including custom `DomainError` subclasses, FastAPI `HTTPException`, and Pydantic `RequestValidationError` (`422`)—are normalized by exception handlers in `app/core/errors.py` into a single deterministic JSON envelope:

```json
{
  "error": {
    "code": "UNRESOLVED_CRITICAL_PRIVACY_FINDINGS",
    "message": "Vui lòng che hoặc xóa toàn bộ thông tin nhạy cảm mức nghiêm trọng (CRITICAL) trước khi xác nhận đăng tải.",
    "request_id": "req_4b82e19a7c01",
    "details": {
      "open_critical_count": 2,
      "finding_ids": ["9a6c11f0-4a12-4c77-8f1c-100000000001"]
    }
  }
}
```

### Canonical HTTP Status & Error Code Mapping

| HTTP Code | Canonical `error.code` Examples | Trigger Condition |
| :---: | :--- | :--- |
| `400` | `BAD_REQUEST`, `MAX_SCREENSHOTS_EXCEEDED` | Malformed multipart input or `> 3` images on a project |
| `401` | `UNKNOWN_DEMO_PERSONA` | Unrecognized `X-Demo-Persona` header value |
| `403` | `FORBIDDEN_ADMIN_REQUIRED`, `FORBIDDEN_STUDENT_REQUIRED`, `FORBIDDEN_NOT_OWNER`, `ADMIN_CONTENT_EDIT_FORBIDDEN`, `STUDENT_CONSENT_REVOKED` | Role violation, cross-student access, admin attempting prose edit, or republishing after consent withdrawal |
| `404` | `RESOURCE_NOT_FOUND`, `PROJECT_NOT_PUBLISHED` | Unknown UUID or requesting a non-`PUBLISHED` slug on `/gallery/*` |
| `409` | `INVALID_STATE_TRANSITION`, `SUBMISSION_LOCKED_FOR_EDIT`, `AI_SIMULATION_REQUIRED`, `STUDENT_CONSENT_SUBMISSION_REQUIRED`, `TERMINAL_REJECTED_STATE` | Finite-state machine violation |
| `413` | `FILE_TOO_LARGE` | Uploaded image exceeds `MAX_UPLOAD_SIZE_MB` (`5 MB`) |
| `422` | `VALIDATION_ERROR`, `UNSUPPORTED_FILE_TYPE`, `INVALID_IMAGE_PAYLOAD`, `UNRESOLVED_CRITICAL_PRIVACY_FINDINGS`, `INVALID_OR_STALE_STUDENT_CONSENT` | Pydantic schema error, `.pbix`/`.xlsx`/`.csv` upload, open critical PII, or mismatched `content_hash` |
| `500` | `INTERNAL_SERVER_ERROR` | Unexpected unhandled exception (stack trace logged server-side only, never leaked to client) |

---

## 4. Logging Conventions

1. **Structured Container-Friendly Output (`stdout`):**
   - Configured in `app/core/logging.py` emitting structured single-line JSON (or clean key-value in local dev) to standard output so `docker compose logs -f backend` is immediately readable.
2. **Request Correlation Middleware:**
   - Generates (or adopts incoming `X-Request-ID`) a `request_id` attached via `contextvars` to every log record within the request lifecycle and returned in the `X-Request-ID` response header.
3. **Required Log Fields on Domain Transitions:**
   - `timestamp`, `level`, `request_id`, `actor_persona`, `actor_role`, `event` (e.g., `submission.transition`), `submission_id`, `from_status`, `to_status`, `duration_ms`.
4. **Privacy-Safe Logging Invariant:**
   - Loggers **must never emit** `matched_excerpt` values from `privacy_findings`, raw note bodies, or uploaded binary streams—logging only `rule_code`, `severity`, and aggregate counts (`critical_count=2`).
