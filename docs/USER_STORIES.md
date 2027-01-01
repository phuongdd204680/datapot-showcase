# User Stories — Datapot Showcase

- **Document ID:** `US-DATAPOT-SHOWCASE-02`
- **Author Role:** Senior Product Manager
- **Story Format:** `As a [role], I want [capability], so that [business value].`
- **Companion Documents:** `docs/PRD.md`, `docs/USER_FLOWS.md`, `docs/ACCEPTANCE_CRITERIA.md`

---

## Story Index & MoSCoW Traceability

| Story ID | Module | Summary | MoSCoW Priority | Formal AC Reference |
| :--- | :--- | :--- | :--- | :--- |
| `US-STU-01` | A. Student Portal | View Student Dashboard, statuses, badges, and points | **Must Have** | `AC-STU-01` |
| `US-STU-02` | A. Student Portal | Submit guided raw project notes & metadata | **Must Have** | `AC-STU-02` |
| `US-STU-03` | A. Student Portal | Upload static screenshots, block raw files & mask sensitive regions | **Must Have** | `AC-STU-03` |
| `US-STU-04` | A. Student Portal | Track submission history & moderator revision feedback | **Must Have** | `AC-STU-04` |
| `US-STU-05` | A. Student Portal | Review and edit AI-generated showcase content side-by-side | **Must Have** | `AC-STU-05` |
| `US-STU-06` | A. Student Portal | Grant explicit publishing consent & submit for moderation | **Must Have** | `AC-STU-06` |
| `US-STU-07` | A. Student Portal | Withdraw pending submission or request unpublish of live showcase | **Should Have** | `AC-STU-07` |
| `US-AI-01` | B. Simulated AI | Generate grounded 4-part case study & social post from rough notes | **Must Have** | `AC-AI-01` |
| `US-AI-02` | B. Simulated AI | Generate 3 selectable project title candidates | **Must Have** | `AC-AI-02` |
| `US-AI-03` | B. Simulated AI | Detect PII and confidential corporate entities with risk scoring | **Must Have** | `AC-AI-03` |
| `US-AI-04` | B. Simulated AI | Mask sensitive text tokens in one click or individually | **Must Have** | `AC-AI-04` |
| `US-AI-05` | B. Simulated AI | Score content quality (0–100) & provide improvement tips | **Must Have** | `AC-AI-05` |
| `US-ADM-01` | C. Admin Dashboard | View submission overview KPIs and filterable moderation queue | **Must Have** | `AC-ADM-01` |
| `US-ADM-02` | C. Admin Dashboard | Inspect full submission detail, privacy scan & student consent receipt | **Must Have** | `AC-ADM-02` |
| `US-ADM-03` | C. Admin Dashboard | Approve, request revision, or reject pending submissions | **Must Have** | `AC-ADM-03` |
| `US-ADM-04` | C. Admin Dashboard | Publish approved projects, feature highlights & execute takedowns | **Must Have** | `AC-ADM-04` |
| `US-ADM-05` | C. Admin Dashboard | Audit immutable moderation and consent history | **Must Have** | `AC-ADM-05` |
| `US-ADM-06` | C. Admin Dashboard | Monitor pipeline funnel, category breakdown & safety analytics | **Should Have** | `AC-ADM-06` |
| `US-PUB-01` | D. Public Showcase | Browse published project gallery & featured project highlights | **Must Have** | `AC-PUB-01` |
| `US-PUB-02` | D. Public Showcase | Search and filter projects by course category, domain & tags | **Must Have** | `AC-PUB-02` |
| `US-PUB-03` | D. Public Showcase | View full sanitized project detail page & copy shareable links | **Must Have** | `AC-PUB-03` |
| `US-SYS-01` | Prototype Demo | Switch demo personas seamlessly over pre-seeded synthetic projects | **Must Have** | `AC-SYS-01` |

---

## Module A — Student Portal Stories

### `US-STU-01` — Student Dashboard & Recognition Summary (`Must Have`)
> **As a** Datapot student, **I want** to see an overview of my project submissions, pending actions, earned digital showcase badges, and reward points on a single dashboard, **so that** I know what needs my attention and feel rewarded for publishing quality work.

**Acceptance Criteria:**
- Displays accurate counts for the active student's `Total Submissions`, `Action Required` (`DRAFT`, `AI_GENERATED`, `REVISION_REQUESTED`), `Published Showcases`, `Earned Badges`, and `Showcase Points`.
- Highlights any submission in `REVISION_REQUESTED` with a direct link to view moderator feedback and edit.
- Displays Digital Showcase Badges and `+100` Showcase Points **only** for projects that have reached `PUBLISHED` status (`0` points for drafts, pending, or rejected items).
- Provides a prominent `"Submit New Project"` call-to-action button.

---

### `US-STU-02` — Guided Low-Friction Project Submission Form (`Must Have`)
> **As a** Datapot student who dislikes writing long articles, **I want** to submit my learning project using simple category selectors and 3 short guided bullet prompts, **so that** I can capture my technical work in under 3 minutes without writer's block.

**Acceptance Criteria:**
- Captures `Course Category` (`POWER_BI`, `FABRIC`, `AI_COPILOT`, `DATA_ANALYTICS`), `Cohort Type` (`OPEN` or `CORPORATE`), `Industry Domain`, `Tools Tags` (1–6 tags), `Data Origin`, `Public Attribution Mode`, and 3 structured note prompts (*Problem/Goal*, *Approach/Solution*, *Insights/Learnings*).
- Automatically defaults `Public Attribution Mode` to `ANONYMIZED_ORG` whenever `Cohort Type == CORPORATE`.
- Allows saving progress as `DRAFT` without triggering AI generation.
- Validates required fields and ≥ 1 attached image before enabling `"Generate Showcase Draft with AI"` (`DRAFT` → `AI_GENERATED`).

---

### `US-STU-03` — Static Project Image Upload & Screenshot Redaction (`Must Have`)
> **As a** Datapot student worried about leaking workplace dashboard figures, **I want** to upload only static screenshots (or pick demo samples) and mask sensitive regions directly in the browser, **so that** confidential logos, tables, and KPI numbers cannot leak online.

**Acceptance Criteria:**
- Accepts 1–3 static images (`PNG`, `JPG`, `WEBP`, up to `5 MB` each) and offers a quick synthetic sample picker for live interview testing.
- Explicitly rejects raw analytical/data files (`.pbix`, `.xlsx`, `.xls`, `.csv`, `.parquet`, `.sql`, `.zip`) with a clear data-protection error message.
- Provides a Canvas redaction/masking box tool allowing the student to draw blur/opaque rectangles over image regions and save a **permanently flattened raster image** (no unmasked underlying pixels served publicly).

---

### `US-STU-04` — Submission History & Status Tracking (`Must Have`)
> **As a** Datapot student, **I want** to view my complete submission history with live status badges, quality scores, and moderator comments, **so that** I always have transparency into where my project stands in the publishing workflow.

**Acceptance Criteria:**
- Lists only submissions owned by the active student persona, ordered by most recently updated.
- Displays current workflow state (`DRAFT`, `AI_GENERATED`, `PENDING_REVIEW`, `REVISION_REQUESTED`, `APPROVED`, `PUBLISHED`, `REJECTED`, `UNPUBLISHED`), Privacy Risk level, Quality Score, and contextual action buttons.
- Clearly surfaces moderator feedback text on `REVISION_REQUESTED` items and rejection explanation on `REJECTED` items.

---

### `US-STU-05` — AI Content Review and Inline Editing (`Must Have`)
> **As a** Datapot student, **I want** to compare my raw notes side-by-side against the AI-generated showcase draft and edit every section freely, **so that** the final published story accurately reflects my technical work and voice.

**Acceptance Criteria:**
- Displays original student notes alongside editable fields for `Title`, `Executive Summary`, `Business Challenge`, `Technical Solution`, `Key Insights`, and `Social Share Caption`.
- Allows editing **only** when the submission is owned by the active student and in `DRAFT`, `AI_GENERATED`, or `REVISION_REQUESTED` state (`BR-02`).
- Locks all content fields to read-only once in `PENDING_REVIEW`, `APPROVED`, `PUBLISHED`, or `REJECTED`.
- Triggers an updated local privacy scan and quality score recalculation whenever the student modifies text or applies masking.

---

### `US-STU-06` — Explicit Student Publishing Consent & Approval (`Must Have`)
> **As a** Datapot student, **I want** to review privacy alerts and explicitly confirm IP ownership, data sanitization, and content approval before my project enters moderation, **so that** nothing is ever published without my informed authorization.

**Acceptance Criteria:**
- Disables `"Approve Content & Submit for Review"` if ≥ 1 `CRITICAL` privacy detection remains unmasked/unresolved or if any of the 3 consent checkboxes is unchecked.
- Upon submission, creates an immutable timestamped Consent Record capturing student ID, consent version, attribution mode, and content hash/snapshot, transitioning state to `PENDING_REVIEW`.
- If a submission returns via `REVISION_REQUESTED` and is edited, resets consent checkboxes and requires signing a new incremented Consent Record before re-entering `PENDING_REVIEW`.

---

### `US-STU-07` — Submission Withdrawal & Consent Revocation (`Should Have`)
> **As a** Datapot student whose job or company confidentiality policy changes, **I want** to withdraw a pending submission or unpublish my live showcase project, **so that** I remain in control of my public professional footprint.

**Acceptance Criteria:**
- Allows owning student to move `PENDING_REVIEW` → `DRAFT` prior to moderation completion.
- Allows owning student to request/trigger `PUBLISHED` → `UNPUBLISHED` (revoking active consent), immediately removing the project from all Public Showcase views and blocking Admin from republishing without fresh student consent.

---

## Module B — Simulated AI Engine Stories

### `US-AI-01` — Grounded Case-Study & Social Copy Generation Simulator (`Must Have`)
> **As a** Datapot student, **I want** the Simulated AI Engine to transform my rough bullet points into a structured 4-section Vietnamese case study and ready-to-share social caption, **so that** I get a professional portfolio narrative immediately without external API dependencies.

**Acceptance Criteria:**
- Executes 100% locally and deterministically in `< 1 second` with zero external LLM API calls.
- Produces non-empty structured sections (`Executive Summary`, `Business Challenge`, `Technical Solution`, `Key Insights`) plus a first-person `Social Share Caption` incorporating course/tool hashtags.
- Preserves student-supplied facts and technical tags tailored to the selected `Course Category` without fabricating unstated numerical KPIs.

---

### `US-AI-02` — Multi-Angle Title Generation Simulator (`Must Have`)
> **As a** Datapot student, **I want** the Simulated AI Engine to suggest 3 distinct showcase titles based on my domain and tools, **so that** I can pick a compelling headline in one click.

**Acceptance Criteria:**
- Deterministically generates 3 distinct title options (*Outcome/Domain-focused*, *Technical-Stack-focused*, *Learning-Story-focused*) relevant to the selected `Course Category` and `Industry Domain`.
- Allows one-click selection of any suggested title or freeform custom editing.

---

### `US-AI-03` — Automated Privacy & Sensitive Information Detection (`Must Have`)
> **As a** Datapot student or moderator, **I want** the system to scan text automatically for personal data (PII) and confidential corporate indicators, **so that** sensitive emails, phone numbers, company names, and exact workplace financials are caught before publication.

**Acceptance Criteria:**
- Deterministically detects `PII_EMAIL`, `PII_PHONE`, `PII_ID`, `CORP_NAME`, `CORP_FINANCE`, and `CORP_SECRET` spans across title and narrative sections.
- Classifies each match as `CRITICAL` or `WARNING` based on rule type, `Cohort Type`, and `Data Origin`.
- Computes aggregate Privacy Risk Level (`HIGH`, `MEDIUM`, `LOW`), enforcing minimum `MEDIUM` scrutiny for all `CORPORATE` cohort submissions.

---

### `US-AI-04` — Context-Preserving Sensitive Data Masking (`Must Have`)
> **As a** Datapot student, **I want** to mask detected sensitive names, numbers, and contact details individually or in one click, **so that** I can sanitize my story in seconds while keeping the sentence readable.

**Acceptance Criteria:**
- Replaces detected spans with clean Vietnamese domain placeholders (e.g., `[Email cá nhân đã ẩn]`, `[Doanh nghiệp cùng ngành]`, `[Số liệu kinh doanh đã chuẩn hóa]`).
- Supports both per-alert `"Mask"` and batch `"Mask All Sensitive Data"` actions.
- Immediately clears resolved `CRITICAL` flags upon re-scan so the student can proceed to consent approval.

---

### `US-AI-05` — Content Quality Scoring & Improvement Recommendations (`Must Have`)
> **As a** Datapot student or moderator, **I want** an objective 0–100 content quality score paired with specific improvement recommendations, **so that** projects meet a high bar before reaching the public showcase.

**Acceptance Criteria:**
- Calculates a deterministic `0–100` score across 5 weighted dimensions: *Problem Clarity (20)*, *Technical Specificity (25)*, *Insights Depth (20)*, *Visual Completeness (20)*, and *Privacy Readiness (15)*.
- Displays quality band label (`Needs Improvement < 60`, `Good 60–79`, `Showcase Ready ≥ 80`).
- Emits specific, actionable Vietnamese coaching recommendations mapped directly to any dimension scoring below threshold, updating live when the student improves content or masks sensitive flags.

---

## Module C — Admin Dashboard Stories

### `US-ADM-01` — Admin Submission Overview & Moderation Queue (`Must Have`)
> **As a** Datapot moderator/admin, **I want** an operational overview and filterable moderation queue prioritized by status and privacy risk, **so that** I can triage incoming student submissions in minutes during end-of-cohort spikes.

**Acceptance Criteria:**
- Displays accurate live counts for `Pending Review`, `Approved (Ready to Publish)`, `Revision Requested`, `Published`, and `High-Risk Queue`.
- Allows filtering the queue by `Status`, `Course Category`, `Cohort Type` (`OPEN` / `CORPORATE`), and `Privacy Risk Level` (`HIGH` / `MEDIUM` / `LOW`).
- Restricts access to `ADMIN` role (`403` for `STUDENT` or `PUBLIC` API requests to admin moderation endpoints).

---

### `US-ADM-02` — Comprehensive Submission Detail & Consent Inspector (`Must Have`)
> **As a** Datapot moderator/admin, **I want** to inspect the formatted story, raw student notes, sanitized screenshots, privacy scan report, quality breakdown, and verified student consent receipt in one screen, **so that** I can make confident, safe moderation decisions.

**Acceptance Criteria:**
- Renders final public preview alongside toggleable original raw student notes, full-size sanitized images, privacy detection audit report, and 0–100 quality sub-scores.
- Explicitly displays the active **Student Consent Receipt** (student identity, consent version, timestamp, attribution preference, data origin declaration).
- Prevents `ADMIN` from directly editing student-consented story text (`BR-02`), directing content change requests through `"Request Revision"`.

---

### `US-ADM-03` — Moderation Decisions: Approve, Request Revision, or Reject (`Must Have`)
> **As a** Datapot moderator/admin, **I want** to approve compliant projects, request targeted revisions with clear instructions, or reject policy-violating submissions, **so that** only authentic, privacy-safe, high-quality work gets cleared for publication.

**Acceptance Criteria:**
- `"Approve"` transitions `PENDING_REVIEW` → `APPROVED` only when an active consent record exists and `0` `CRITICAL` privacy alerts remain.
- `"Request Revision"` transitions `PENDING_REVIEW` (or `APPROVED`) → `REVISION_REQUESTED`, enforcing mandatory selection of a revision category and non-empty feedback note visible to the student.
- `"Reject"` transitions `PENDING_REVIEW` → `REJECTED`, enforcing a mandatory rejection category and written reason, locking the submission permanently.

---

### `US-ADM-04` — Project Publication, Highlight Curation & Emergency Takedown (`Must Have`)
> **As a** Datapot moderator/admin, **I want** to publish approved projects to the public gallery, spotlight top projects as featured highlights, and unpublish any project immediately if needed, **so that** Datapot curates strong brand social proof while retaining rapid governance control.

**Acceptance Criteria:**
- `"Publish"` transitions `APPROVED` → `PUBLISHED` (and optional atomic `"Approve & Publish"` executes `PENDING_REVIEW` → `APPROVED` → `PUBLISHED`), stamping `published_at` and immediately exposing the project in Public Showcase.
- Allows toggling `is_highlighted` (*Featured Project Highlight*) during or after publication.
- Credits the owning student's Digital Showcase Badge and `+100` Showcase Points idempotently on first publication.
- `"Unpublish"` transitions `PUBLISHED` → `UNPUBLISHED` with a mandatory takedown reason and removes public visibility immediately.

---

### `US-ADM-05` — Immutable Moderation & Consent History (`Must Have`)
> **As a** Datapot platform administrator, **I want** an append-only chronological audit trail of every state change, consent version, and moderator decision, **so that** Datapot can prove publishing permission and privacy review governance at any time.

**Acceptance Criteria:**
- Logs every state transition (`actor_id`, `actor_role`, `from_state`, `to_state`, `action`, `reason_or_note`, `created_at`) both per submission and in a global moderation history view.
- Audit records are immutable (no update or delete endpoints exposed).

---

### `US-ADM-06` — Moderation & Showcase Operational Analytics (`Should Have`)
> **As a** Datapot marketing or product lead, **I want** to view pipeline funnel metrics, published projects by course category, average quality score, and privacy flags caught, **so that** I can measure showcase growth and AI guardrail effectiveness.

**Acceptance Criteria:**
- Computes accurate real-time aggregates from database state: submission counts per lifecycle status, published counts across the 4 course categories, overall moderation approval rate, average quality score, and count of sensitive spans masked prior to publication.

---

## Module D — Public Showcase Stories

### `US-PUB-01` — Public Published Gallery & Project Highlights (`Must Have`)
> **As a** prospective student or corporate L&D visitor, **I want** to browse an inspiring gallery of published student projects and featured highlights on *"Góc sản phẩm học viên"*, **so that** I can see concrete proof of practical skills gained at Datapot.

**Acceptance Criteria:**
- Accessible without login and renders **strictly `PUBLISHED` projects only** (`BR-08`).
- Displays a curated **Project Highlights** strip at the top for `PUBLISHED` items marked `is_highlighted == true`.
- Respects each author's chosen `Public Attribution Mode` (`FULL_PROFILE` vs. `ANONYMIZED_ORG`).

---

### `US-PUB-02` — Course Category Navigation, Search & Multi-Facet Filtering (`Must Have`)
> **As a** public visitor, **I want** to search keywords and filter projects by Course Category (*Power BI, Microsoft Fabric, AI & Copilot, Data Analytics*), Industry Domain, and Highlights, **so that** I can quickly discover examples relevant to my career or enterprise training needs.

**Acceptance Criteria:**
- Provides dedicated Course Category tabs with accurate `PUBLISHED` project counts.
- Supports combinable keyword search + Course Category + Industry Domain + Tools tag + Highlights-only filtering with `< 300 ms` local response time and clear empty-state reset controls.

---

### `US-PUB-03` — Sanitized Project Detail Page & One-Click Social Sharing (`Must Have`)
> **As a** public visitor or proud student author, **I want** to view a clean, dedicated project showcase page with sanitized screenshots, structured case study, earned badge, and one-click share buttons, **so that** the project serves as a credible portfolio link on LinkedIn, Facebook, or a CV.

**Acceptance Criteria:**
- Renders project title, course & domain metadata, tools tags, flattened sanitized images, 4-part structured story, author attribution card, and verified Digital Showcase Badge.
- Provides working `"Copy Portfolio Link"` and `"Copy Social Share Post"` actions.
- Returns `404 Not Found` immediately if the requested project ID is in any state other than `PUBLISHED`.

---

## Prototype Enablement Story

### `US-SYS-01` — Instant Demo Persona Switcher & Pre-Seeded Synthetic Dataset (`Must Have`)
> **As a** technical interview presenter or evaluator, **I want** a one-click top-bar Demo Persona Switcher backed by realistic synthetic Vietnamese projects across all workflow states, **so that** I can demonstrate every student, AI, admin, and public flow end-to-end in under 5 minutes with zero login setup.

**Acceptance Criteria:**
- Persistent header control switches active session context seamlessly across `Student (Open Class)`, `Student (Corporate Class)`, `Admin (Moderator)`, and `Public Visitor`.
- Application boots pre-seeded with 100% synthetic Vietnamese projects covering `DRAFT`, `AI_GENERATED`, `PENDING_REVIEW`, `REVISION_REQUESTED`, `APPROVED`, `PUBLISHED` (highlighted & regular across Power BI, Fabric, AI & Copilot, Data Analytics), `REJECTED`, and `UNPUBLISHED`.
