# Security & Data Governance Design — Datapot Showcase

- **Document ID:** `SEC-DATAPOT-SHOWCASE-03`
- **Author Role:** Senior Solution Architect & Backend Architect
- **Companion Documents:** `docs/ARCHITECTURE.md`, `docs/DATABASE_DESIGN.md`, `docs/API_DESIGN.md`, `docs/STATE_MACHINE.md`

---

## 1. Security Posture & Prototype Boundary

Because Datapot's core business obstacle is **learner and enterprise anxiety over confidential data leakage** (*"sợ lộ dữ liệu công ty"*), security and privacy controls are treated as first-class domain features rather than afterthoughts—while using a **transparent, frictionless Demo Authentication Mechanism** tailored for technical interview evaluation instead of external OAuth/SSO infrastructure.

---

## 2. Documented Demo Authentication & Access Control

### 2.1 Demo Authentication Mechanism (`X-Demo-Persona`)
Instead of external OAuth2 / Microsoft Entra ID (explicitly out-of-scope for an offline-capable assessment prototype), authentication works via an allowlisted **Server-Side Demo Persona Registry**:

| `X-Demo-Persona` Header Value | Resolved Role | Linked Entity | Interview Demo Purpose |
| :--- | :--- | :--- | :--- |
| `student-open-01` | `STUDENT` | `students.persona_key = 'student-open-01'` (*Nguyễn Minh Anh · Open Cohort*) | Submit & manage B2C Power BI / Data projects |
| `student-corp-01` | `STUDENT` | `students.persona_key = 'student-corp-01'` (*Trần Hoàng Nam · Corporate Cohort*) | Test B2B confidentiality defaults & masking |
| `admin-mod-01` | `ADMIN` | Server Admin Registry (*Lê Thu Hà · Datapot Moderator*) | Triage queue, request revision, approve & publish |
| `public-visitor` *(or header omitted)* | `PUBLIC` | Unauthenticated Visitor | Browse *"Góc sản phẩm học viên"* read-only |

- **Fail-Closed Validation:** Any unknown `X-Demo-Persona` string returns `401 Unauthorized` (`UNKNOWN_DEMO_PERSONA`).
- **Environment Kill-Switch:** `DEMO_AUTH_ENABLED=true` is explicitly gated behind non-production environments (`APP_ENV != "production"`). In a production rollout, only the FastAPI `get_current_actor()` dependency is replaced with OIDC JWT verification—all downstream RBAC and ownership guards remain unchanged.

### 2.2 Role & Resource Ownership Access Matrix

| Resource / Action | `PUBLIC` | `STUDENT` (Owner) | `STUDENT` (Other) | `ADMIN` |
| :--- | :---: | :---: | :---: | :---: |
| Read Public Showcase Gallery & `PUBLISHED` Detail | Allow | Allow | Allow | Allow |
| Read Non-`PUBLISHED` Submission via Gallery Endpoint | **Deny (`404`)** | **Deny (`404`)** | **Deny (`404`)** | **Deny (`404`)** |
| Create Project / Run Simulated AI | Deny (`403`) | **Allow** | N/A | Deny (`403`) |
| Read Full Project, Raw Notes & Privacy Findings | Deny (`403`) | **Allow** | Deny (`403`) | **Allow** |
| Edit Notes, Story Text, Masks, or Upload Images | Deny (`403`) | **Allow** *(only in `DRAFT`, `AI_GENERATED`, `REVISION_REQUESTED`)* | Deny (`403`) | **Deny (`403`)** *(must request revision)* |
| Sign Student Publishing Consent (`T05` / `T11`) | Deny (`403`) | **Allow** | Deny (`403`) | **Deny (`403`)** |
| Withdraw Pending Submission / Revoke Consent | Deny (`403`) | **Allow** | Deny (`403`) | Deny (`403`) |
| View Moderation Queue, Global Audit Log & Admin Stats | Deny (`403`) | Deny (`403`) | Deny (`403`) | **Allow** |
| Approve, Request Revision, Reject, Publish, Unpublish | Deny (`403`) | **Deny (`403`)** | **Deny (`403`)** | **Allow** |

---

## 3. Input Validation & Injection Defense

1. **Strict Pydantic v2 Schemas:**
   - All request models set `model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)` so unexpected payload properties fail immediately with `422`.
   - Bounded text lengths (`selected_title`: `10..255` chars; guided notes & story sections: `20..4,000` chars; `tools_tags`: `1..6` items of `2..40` chars each) prevent payload abuse.
   - Enumerated fields (`course_code`, `cohort_type`, `data_origin`, `attribution_mode`, `reason_category`) validate against strict Python `StrEnum` definitions.
2. **XSS & HTML Sanitization:**
   - Narrative fields are stored and rendered as **plain text paragraphs** (never injected via `dangerouslySetInnerHTML`).
   - Backend input normalizer strips control characters and raw `<script>` / HTML tags on ingestion.
3. **SQL Injection Prevention:**
   - 100% of database queries execute through SQLAlchemy 2.0 bound parameters—zero string-interpolated SQL statements exist anywhere in the codebase.

---

## 4. File Upload Restrictions & Visual Asset Safety

Raw BI models and spreadsheets frequently carry complete underlying corporate tables hidden behind summary charts. Upload security enforces defense-in-depth:

1. **Hard Denylist of Analytical & Executable Formats:**
   - Any filename or content stream matching `.pbix`, `.pbit`, `.xlsx`, `.xls`, `.csv`, `.tsv`, `.parquet`, `.sql`, `.json`, `.zip`, `.rar`, `.html`, `.svg` (blocked due to embedded `<script>` XSS vector), or executables is rejected immediately with `422 UNSUPPORTED_FILE_TYPE`.
2. **Three-Step Raster Image Verification (`PNG`, `JPG`, `WEBP` Only):**
   - **Step 1 — Size Cap:** Stream read aborted if payload exceeds `MAX_UPLOAD_SIZE_MB` (`5 MB`) or project already holds `3` screenshots.
   - **Step 2 — Magic-Byte & Pillow Decode:** Verified with Python `Pillow` (`Image.open()` + `verify()` + format check `IN {'PNG', 'JPEG', 'WEBP'}`), defeating renamed files (e.g., `payroll.xlsx` renamed to `payroll.png`).
   - **Step 3 — Clean Re-Encode & EXIF Stripping:** Re-saved as a clean RGB/RGBA bitmap (`PNG`/`WEBP`), stripping embedded EXIF metadata (author usernames, GPS, workstation paths).
3. **Path Traversal & Safe Serving:**
   - Original user filenames are discarded; files are saved under `/app/storage/uploads/{uuid4}.png`.
   - `GET /api/v1/files/{filename}` validates `^[a-zA-Z0-9_-]+\.(png|jpg|jpeg|webp)$`, verifies `resolved_path.is_relative_to(STORAGE_DIR)`, and sets `X-Content-Type-Options: nosniff` and `Content-Security-Policy: default-src 'none'`.
4. **Permanent Rasterized Visual Redaction:**
   - When a student applies redaction rectangles in the browser Canvas Blur Tool, pixels under masked regions are overwritten in the exported bitmap before upload—ensuring no CSS-only mask can ever be inspected or removed in browser DevTools.

---

## 5. Data Masking & Public Attribution Projection

1. **Two-Tier Text Sensitivity Gate:**
   - `CRITICAL` findings (`PII_EMAIL`, `PII_PHONE`, `PII_ID`, `CORP_SECRET`, and `CORP_NAME` / `CORP_FINANCE` in corporate/workplace contexts) act as a **hard gate** blocking submission to moderation until masked or deleted.
   - Deterministic masking replaces sensitive values with non-reversible placeholders (`[Email cá nhân đã ẩn]`, `[SĐT đã ẩn]`, `[Mã định danh đã ẩn]`, `[Doanh nghiệp cùng ngành]`, `[Số liệu kinh doanh đã chuẩn hóa]`).
2. **Public DTO Projection (Zero Data Over-Fetching):**
   - Public gallery endpoints (`GET /api/v1/gallery/*`) serialize through dedicated `PublicProjectCardDTO` and `PublicProjectDetailDTO` schemas that **physically omit** `raw_problem_note`, `raw_approach_note`, `raw_insights_note`, `privacy_findings`, `student.email`, and internal moderator notes.
   - When `approved_attribution_mode == 'ANONYMIZED_ORG'` (default for `CORPORATE` cohorts), the serializer suppresses `student.company_label` and `student.cohort_code`, emitting `"Học viên Khóa Doanh nghiệp"` instead.

---

## 6. Secrets & Configuration Management

- Zero secrets, database passwords, or environment URLs are hardcoded in source files; all runtime parameters load via `pydantic-settings` from environment variables.
- `.gitignore` excludes `.env`, local SQLite/Postgres volumes, and runtime `/storage/uploads/*`.
- Only `.env.example` with non-sensitive local development defaults (`datapot_local_dev`) is committed to Git.
- Zero external AI API keys (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, etc.) exist in the architecture, completely eliminating credential leakage risk during code review or repository sharing.

---

## 7. Cryptographic Consent Integrity & Immutable Audit Trail

1. **Content-Hash Consent Binding (`SHA-256`):**
   - Whenever `generated_contents` or `projects.screenshots` changes, the backend computes:
     `content_hash = sha256(canonical_json(selected_title, sections, social_caption, screenshot_filenames, attribution_mode))`
   - Signing `student_consents` records `approved_content_hash = content_hash`.
   - Both `ADMIN_APPROVE` (`T07`) and `ADMIN_PUBLISH` (`T12`) assert `active_consent.approved_content_hash == generated_contents.content_hash`, guaranteeing that not a single character or image changed after the student clicked approve.
2. **Append-Only Audit Ledger (`admin_moderations`):**
   - Every lifecycle command appends an immutable event row recording `actor_persona_key`, `actor_role`, `action`, `from_status`, `to_status`, `reason_category`, `note`, and `created_at`.
   - No `UPDATE` or `DELETE` service methods or REST endpoints exist for `admin_moderations` or `student_consents` (revocation only sets `is_active = FALSE` and `withdrawn_at = NOW()`, preserving full historical evidence).
