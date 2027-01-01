# Product Requirements Document (PRD) — Datapot Showcase

- **Document ID:** `PRD-DATAPOT-SHOWCASE-02`
- **Author Role:** Senior Product Manager
- **Upstream References:** `docs/BUSINESS_ANALYSIS.md`, `assessment/Bài khảo sát - Frontier AI Deployment Engineer.pdf`
- **Target Artifact:** Interview-Ready Working Prototype (100% Synthetic Data · Local Deterministic Simulated AI · Zero External Integrations)

---

## 1. Product Concept & Prototype Design Principles

**Datapot Showcase** is an end-to-end web platform enabling Datapot Analytics students (across Power BI, Microsoft Fabric, AI & Copilot, and Data Analytics courses) to turn raw learning projects into polished, privacy-safe public case studies with minimal writing effort, explicit student consent, and lightweight admin moderation.

### Prototype Optimization Principles (Anti-Over-Engineering)
To maximize clarity and reliability during a **3–5 minute live technical interview demonstration**, the product specification deliberately avoids enterprise bloat:
1. **Three Focused Workspaces + One Local AI Service:** All stakeholder needs consolidate cleanly into **Student Portal**, **Admin Dashboard**, and **Public Showcase (*"Góc sản phẩm học viên"*)**, powered by a deterministic local **Simulated AI Engine**.
2. **Instant Demo Persona Switcher (No Auth Friction):** Instead of building OAuth, password resets, or multi-tier RBAC admin trees, a persistent top-bar **Demo Persona Switcher** lets the presenter switch in one click between:
   - `Student (Open Class)` — B2C learner submitting a Power BI / Fabric project.
   - `Student (Corporate Class)` — B2B enterprise trainee testing confidential-data masking.
   - `Admin (Moderator)` — Internal Datapot reviewer managing triage, revision requests, approval, and publication.
   - `Public Visitor` — Unauthenticated visitor browsing *"Góc sản phẩm học viên"*.
3. **Inspectable Deterministic AI:** Every AI feature (narrative drafting, title suggestions, PII/confidentiality detection, masking, quality rubric scoring, and coaching tips) runs locally in `< 1 second` with deterministic, explainable outputs—zero external API keys or network failures.
4. **Static Visuals Only:** Only static images (`PNG`, `JPG`, `WEBP`) are accepted; raw data/model files (`.pbix`, `.xlsx`, `.csv`, `.parquet`) are rejected at upload to eliminate underlying dataset leakage by design.

---

## 2. Product Modules Specification

### Module A — Student Portal

#### A.1 Student Dashboard
- **Summary KPI Strip:** Displays active student's `Total Submissions`, `Action Required` count (drafts/revisions), `Published Projects`, `Earned Digital Badges`, and `Showcase Points`.
- **Action Banner:** Highlights immediate next actions (e.g., *"1 submission has moderator revision feedback"* or *"1 AI draft awaits your approval"*).
- **Primary CTA:** Prominent `"Submit New Project"` button launching the submission form.
- **Earned Recognition Shelf:** Displays unlocked course showcase badges (awarded strictly after publication) and milestone progress toward course discount tiers.

#### A.2 Project Submission Form
Low-friction structured form designed for completion in under 3 minutes:
- **Course Category (Required, Single Select):**
  - `POWER_BI` (*Power BI & Business Intelligence*)
  - `FABRIC` (*Microsoft Fabric & Modern Data Engineering*)
  - `AI_COPILOT` (*AI, Copilot & Automation*)
  - `DATA_ANALYTICS` (*SQL & Data Analytics Fundamentals*)
- **Cohort Type (Required):** `OPEN` (*Lớp mở — Public*) or `CORPORATE` (*Lớp doanh nghiệp — B2B*).
- **Cohort / Class Code (Optional text / preset):** e.g., `PBI-K42`, `FAB-DN-08`.
- **Industry Domain (Required, Single Select):** `Retail & E-Commerce`, `Finance & Banking`, `Supply Chain & Logistics`, `HR & People Analytics`, `Marketing & Sales`, `Manufacturing & Operations`, `General / Education`.
- **Tools & Techniques Tags (Multi-select / Chips, 1–6 tags):** e.g., `DAX`, `Star Schema`, `Power Query`, `Fabric Lakehouse`, `Medallion Architecture`, `Copilot Studio`, `Prompt Engineering`, `Python`, `SQL`.
- **Guided Raw Notes (3 short text areas, 30–1,000 chars each):**
  1. *Business Problem / Goal* (*Bài toán hoặc mục tiêu dự án*)
  2. *Approach & Solution* (*Cách thực hiện & công cụ áp dụng*)
  3. *Key Insights / Learning Outcome* (*Kết quả phát hiện hoặc bài học tâm đắc*)
- **Data Sensitivity & Attribution Controls:**
  - *Data Origin Declaration:* `SYNTHETIC_PUBLIC` (*100% Synthetic or Public Dataset*) vs. `ANONYMIZED_WORKPLACE` (*Anonymized / Scaled Workplace Scenario*).
  - *Public Attribution Mode:* `FULL_PROFILE` (*Show Full Name & Role*) vs. `ANONYMIZED_ORG` (*Show Name Only — Hide/Anonymize Employer*). *(Defaults to `ANONYMIZED_ORG` when Cohort Type is `CORPORATE`.)*
- **Actions:** `"Save Draft"` (`DRAFT`) or `"Generate Showcase Draft with AI"` (`DRAFT` → `AI_GENERATED`).

#### A.3 Project Image Upload & Redaction Helper
- **Upload Constraints:** Supports 1–3 static images (`PNG`, `JPG`, `WEBP`, max `5 MB` each). Strictly blocks `.pbix`, `.xlsx`, `.xls`, `.csv`, `.tsv`, `.parquet`, `.zip`, `.sql` with an explicit security explanation toast.
- **Quick Demo Sample Picker:** Allows selecting from 4 pre-built synthetic dashboard screenshots (including one containing synthetic confidential KPI cards/company logo) so live demos do not depend on local file hunting.
- **Interactive Redaction / Mask Box Tool:** Lightweight HTML5 Canvas overlay tool allowing the student to draw solid/pixelated redaction boxes over sensitive numbers, logos, or table columns on any uploaded screenshot and save a **permanently flattened image** prior to submission.

#### A.4 Submission History
- Chronological list of the student's projects showing: `Project Title`, `Course Category`, `Status Badge`, `Privacy Risk Level`, `Quality Score (/100)`, `Updated Timestamp`, and contextual actions:
  - `DRAFT`: *Edit Draft*, *Run Simulated AI*, *Delete Draft*
  - `AI_GENERATED`: *Review & Approve Content*
  - `REVISION_REQUESTED`: *View Moderator Feedback & Edit*
  - `PENDING_REVIEW` / `APPROVED`: *View Read-Only Snapshot*, *Withdraw to Draft*
  - `PUBLISHED`: *View Live Showcase*, *Copy Social Share Text*, *Request Unpublish*
  - `REJECTED` / `UNPUBLISHED`: *View Reason*

#### A.5 Content Review and Editing
Split-screen workspace unlocked in `AI_GENERATED` and `REVISION_REQUESTED` states:
- **Left / Collapsible Panel:** Original student raw bullet notes + Moderator Revision Feedback banner (if in `REVISION_REQUESTED`).
- **Main Editor Panel:**
  - **Title Selector & Custom Input:** Radio/chip picker for 3 AI-generated title candidates or custom student-edited title.
  - **Editable Structured Case Study Sections:** `Executive Summary`, `Business Challenge`, `Technical Solution & Architecture`, and `Key Insights & Impact`.
  - **Editable Social Share Snippet:** Pre-formatted first-person LinkedIn/Facebook caption with hashtags.
- **Right Guardrail Sidebar:**
  - **Privacy Detection Alerts:** Lists detected sensitive spans (`CRITICAL` in red, `WARNING` in amber) with one-click `"Mask This"` and `"Mask All Detected"` actions.
  - **Content Quality Score Card (0–100):** Visual progress ring + sub-scores + actionable **Improvement Recommendations** list. Updateable on demand via `"Re-Scan & Re-Score"` after manual edits, or `"Re-Generate AI Draft"` (with confirmation before overwriting manual edits).

#### A.6 Student Consent and Approval
Mandatory Human-in-the-Loop gate at the bottom of the Content Review workspace:
- **Pre-Check Validation:** Submit button remains disabled if any `CRITICAL` privacy alert remains unmasked/unresolved in the final edited text or if fewer than 1 project image is attached.
- **Three Required Checkboxes:**
  1. *Originality & Ownership:* Confirming the project is the student's work; student retains IP ownership while granting Datapot a non-exclusive, revocable license to display the showcase.
  2. *Data Confidentiality & Privacy:* Confirming no real confidential company figures, client secrets, or personal data remain in text or screenshots.
  3. *Content Approval:* Approving the exact edited narrative, title, attribution mode, and sanitized visuals for moderation and public showcase display.
- **Primary Action:** `"Approve Content & Submit for Moderation"` (records immutable consent snapshot and transitions `AI_GENERATED` / `REVISION_REQUESTED` → `PENDING_REVIEW`).

---

### Module B — Simulated AI Engine

All Module B capabilities run deterministically inside the backend without external network calls.

#### B.1 Content Generation Simulator
- **Mechanism:** Domain-aware template and slot-synthesis engine keyed by `Course Category`, `Industry Domain`, `Tools Tags`, and sentence parsing of the 3 raw student note fields.
- **Grounded Drafting Rule:** Restructures and elevates prose clarity in professional Vietnamese (preserving English technical terms like `DAX`, `Star Schema`, `Lakehouse`, `RAG`, `Copilot`) **without inventing numerical metrics** not present in student input.
- **Outputs:** Structured JSON containing `executive_summary`, `challenge_section`, `solution_section`, `insights_section`, and `social_caption`.

#### B.2 Title Generation Simulator
- Generates 3 distinct title options per run:
  1. **Outcome / Domain Angle:** e.g., *"Tối ưu Báo cáo Doanh thu & Tồn kho ngành Bán lẻ với Power BI"*
  2. **Technical / Architecture Angle:** e.g., *"Ứng dụng Star Schema & DAX Time Intelligence trong Phân tích Chuỗi Bán lẻ"*
  3. **Learner Journey Angle:** e.g., *"Từ Dữ liệu Phân tán đến Dashboard Điều hành Trực quan sau Khóa Power BI"*

#### B.3 Privacy Detection
Deterministic multi-rule scanner inspecting title, raw notes, and generated/edited sections:

| Rule Code | Category | Trigger Pattern (Synthetic/Heuristic Examples) | Severity |
| :--- | :--- | :--- | :--- |
| `PII_EMAIL` | Personal Email | Standard email regex (`name@domain.com`) | `CRITICAL` |
| `PII_PHONE` | Phone Number | VN mobile/landline formats (`09x`, `+84`, 10-digit patterns) | `CRITICAL` |
| `PII_ID` | Personal / Tax / Emp ID | `CCCD`, `CMND`, `MST`, `EMP-xxxx`, 9–12 digit ID tokens | `CRITICAL` |
| `CORP_NAME` | Named Company Entity | Prefixes/suffixes (`Công ty TNHH`, `CTCP`, `Tập đoàn`, `JSC`, `Corp`, plus seeded synthetic client list) | `CRITICAL` (if `CORPORATE` cohort) / `WARNING` (if `OPEN` cohort) |
| `CORP_FINANCE` | Exact Financial Metric | Exact currency strings (`\d+([.,]\d+)?\s*(tỷ|triệu|nghìn|VNĐ|VND|USD|\$)`) | `CRITICAL` (if `ANONYMIZED_WORKPLACE` or `CORPORATE`) / `WARNING` (if `SYNTHETIC_PUBLIC`) |
| `CORP_SECRET` | Internal URL / Credential | `internal.`, `.local`, `jdbc:`, `Server=`, `Bearer `, `api_key`, `mật` | `CRITICAL` |

- **Aggregate Privacy Risk Level:**
  - `HIGH`: ≥ 1 unresolved `CRITICAL` detection.
  - `MEDIUM`: 0 unresolved `CRITICAL`, ≥ 1 unresolved `WARNING` OR `Cohort Type == CORPORATE`.
  - `LOW`: 0 unresolved detections AND `Cohort Type == OPEN`.

#### B.4 Sensitive Data Masking
- **Deterministic Token Masker:** Maps each detected span to a readable, context-preserving placeholder:
  - `PII_EMAIL` → `[Email cá nhân đã ẩn]`
  - `PII_PHONE` → `[SĐT đã ẩn]`
  - `PII_ID` → `[Mã định danh đã ẩn]`
  - `CORP_NAME` → `[Doanh nghiệp cùng ngành]` (or domain-specific `[Doanh nghiệp Bán lẻ / Tài chính]`)
  - `CORP_FINANCE` → `[Số liệu kinh doanh đã chuẩn hóa]`
  - `CORP_SECRET` → `[Đường dẫn nội bộ đã gỡ]`
- Supports **Single-Span Masking** and **One-Click Mask All** while keeping narrative grammar readable.

#### B.5 Content Quality Scoring
Deterministic `0–100` rubric calculator:
1. **Problem Clarity (`0–20` pts):** Length, domain context presence, and clear target problem/user mention.
2. **Technical Specificity (`0–25` pts):** Presence of specific tools/tags (`≥ 2` tags) and technical implementation details in solution text.
3. **Insights & Learning Depth (`0–20` pts):** Articulation of concrete analytical findings, decisions supported, or personal learning takeaways.
4. **Visual Completeness (`0–20` pts):** At least 1 valid image (`15 pts`), 2+ images or verified redaction check (`+5 pts`).
5. **Privacy & Editorial Readiness (`0–15` pts):** `15 pts` when 0 `CRITICAL` flags and `0` `WARNING` flags (`7 pts` if warnings remain, `0 pts` if critical flags remain).
- **Quality Bands:** `0–59` (*Needs Improvement*), `60–79` (*Good*), `80–100` (*Showcase Ready*).

#### B.6 Content Improvement Recommendations
Rule-driven engine returning 1–4 prioritized, concrete action bullets whenever sub-scores fall below maximum:
- Missing/short problem context → *"Bổ sung bối cảnh bài toán: Báo cáo/ứng dụng này phục vụ ai và giải quyết khó khăn gì?"*
- Low technical specificity → *"Nêu rõ kỹ thuật cốt lõi đã áp dụng (ví dụ: mô hình Star Schema, hàm DAX, Medallion Lakehouse, hay cấu trúc Prompt)."*
- Thin outcome/insight → *"Thêm 1–2 phát hiện chính (Key Insights) hoặc giá trị thực tế mà giải pháp mang lại."*
- Missing screenshot → *"Tải lên ít nhất 1 ảnh chụp màn hình Dashboard/ứng dụng (đã che số liệu nhạy cảm)."*
- Unresolved privacy flags → *"Sử dụng tính năng 'Che tự động' để xử lý các thông tin nhạy cảm đang được cảnh báo đỏ."*

---

### Module C — Admin Dashboard

#### C.1 Submission Overview
- Top-level KPI cards: `Pending Review`, `Approved (Ready to Publish)`, `Revision Requested`, `Published Showcases`, and `High-Risk Privacy Queue`.
- Quick filter shortcuts clicking directly into filtered views of the Moderation Queue.

#### C.2 Moderation Queue
- Structured table displaying: `Submission ID`, `Project Title`, `Student Name (& Cohort Type badge: Open / Corporate)`, `Course Category`, `Privacy Risk Badge (LOW/MEDIUM/HIGH)`, `Quality Score (/100)`, `Current Status`, and `Submitted At`.
- Filters by `Status`, `Course Category`, `Cohort Type`, and `Privacy Risk Level`; sorts by `Oldest Pending First` (FIFO SLA) or `Highest Quality Score`.

#### C.3 Submission Detail (Moderation Inspector)
Comprehensive single-page review view containing:
- **Content Preview Tab:** Exact title, structured narrative, social caption, and zoomable sanitized screenshots as they will appear publicly.
- **Raw vs. Edited Diff / Notes Panel:** Original student input bullets for authenticity comparison.
- **Governance & Safety Panel:**
  - Full Privacy Detection Report (showing resolved masks + any remaining `WARNING` flags).
  - Content Quality Score breakdown (`0–100`).
  - **Verified Student Consent Receipt:** Displays consenting student ID, timestamp, attribution mode (`FULL_PROFILE` vs. `ANONYMIZED_ORG`), data origin declaration, and consent version.

#### C.4 Moderation & Publishing Actions
Contextual action controls governed by state machine rules:
- On `PENDING_REVIEW`:
  - **Approve Submission** (`PENDING_REVIEW` → `APPROVED`): Optional internal reviewer note.
  - **Request Revision** (`PENDING_REVIEW` → `REVISION_REQUESTED`): Requires selecting a revision reason category (*Privacy / Unmasked Screenshot*, *Need More Technical Detail*, *Formatting / Clarity*) + mandatory feedback text for the student.
  - **Reject Submission** (`PENDING_REVIEW` → `REJECTED`): Requires rejection reason (*Policy / Confidentiality Violation*, *Plagiarism / Non-Original*, *Spam / Off-Topic*) + mandatory explanation.
- On `APPROVED`:
  - **Publish to Public Showcase** (`APPROVED` → `PUBLISHED`): Includes toggle for **`Project Highlight / Featured`** (*"Góc vinh danh / Sản phẩm nổi bật"*) and confirms course category placement. *(UI may also offer a two-step-logged `"Approve & Publish"` convenience button on `LOW`-risk `PENDING_REVIEW` items to keep live demo clicks snappy while recording both transitions.)*
  - **Return for Revision** (`APPROVED` → `REVISION_REQUESTED`): If a pre-publish spot check catches an issue.
- On `PUBLISHED`:
  - **Toggle Featured Highlight** (metadata update without unpublishing).
  - **Unpublish / Takedown** (`PUBLISHED` → `UNPUBLISHED`): Immediately removes project from Public Showcase with logged takedown reason.

#### C.5 Moderation History
- **Per-Submission Timeline:** Embedded at the bottom of Submission Detail showing every transition from creation through AI generation, student consent, revision loops, approval, and publication.
- **Global Audit Log Tab:** Chronological table of all moderation events across the platform (immutable append-only records).

#### C.6 Analytics
Lightweight prototype operational analytics dashboard (no external BI embed required):
- **Pipeline Funnel Bar:** Counts across `Draft` → `AI Generated` → `Pending Review` → `Approved` → `Published` (plus `Revision Requested` / `Rejected`).
- **Published Projects by Course Category:** Breakdown across Power BI, Microsoft Fabric, AI & Copilot, and Data Analytics.
- **Governance Health Metrics:** `Approval Rate (%)`, `Average Content Quality Score`, and `Total Sensitive Data Flags Masked Before Publication`.

---

### Module D — Public Showcase (*"Góc sản phẩm học viên"*)

#### D.1 Published Project Gallery
- Publicly accessible landing page displaying **only `PUBLISHED` projects**.
- Each Project Card displays: primary sanitized thumbnail, Course Category pill, Industry Domain tag, Project Title, 2-line Executive Summary, Author Display Name (formatted per chosen Attribution Mode), Earned Digital Badge icon, and *"Featured"* ribbon (if highlighted).

#### D.2 Search and Filters
- **Keyword Search:** Instant case-insensitive match across Title, Summary, Tools Tags, and Industry Domain.
- **Filter Controls:**
  - Course Category tabs (`All`, `Power BI`, `Microsoft Fabric`, `AI & Copilot`, `Data Analytics`)
  - Industry Domain dropdown
  - Tool / Skill tag filter
  - `"Highlights Only"` toggle
- **Sort Options:** `Featured First` (default) or `Newest Published`.

#### D.3 Project Detail Page
- Dedicated shareable route (`/showcase/:slug-or-id`) featuring:
  - Hero header with Course Category, Industry Domain, Tools & Techniques chips, Published Date, and Author Attribution Card + verifiable **Datapot Showcase Digital Badge**.
  - Sanitized Screenshot Viewer (carousel / lightbox serving only flattened sanitized images).
  - Structured Case Study (`Executive Summary`, `Business Challenge`, `Technical Solution`, `Key Insights & Takeaways`).
  - **Share Actions:** `"Copy Project Link"` and `"Copy Ready-to-Share Social Post"` with instant clipboard feedback.

#### D.4 Course Categories
- First-class navigation taxonomy grouping projects into Datapot's 4 flagship tracks with category descriptions and published project counts.

#### D.5 Project Highlights
- Top hero section (*"Sản phẩm học viên tiêu biểu" / Featured Highlights*) surfacing up to 3–6 admin-curated `PUBLISHED` projects marked `is_highlighted = true` to inspire visitors and prospective students immediately on page load.

---

## 3. Explicit Business Rules

| Rule ID | Rule Topic | Authoritative Business Rule Specification |
| :--- | :--- | :--- |
| **BR-01** | **Who Can Submit** | Only authenticated/active `STUDENT` personas (both `OPEN` and `CORPORATE` cohorts) can create new project submissions and run the Simulated AI generator. `ADMIN` and `PUBLIC` users cannot create student submissions. |
| **BR-02** | **Who Can Edit** | **Only the owning `STUDENT`** can edit project text, titles, tags, attribution mode, or images—and **only** when the submission is in `DRAFT`, `AI_GENERATED`, or `REVISION_REQUESTED`. Once in `PENDING_REVIEW`, `APPROVED`, `PUBLISHED`, or `REJECTED`, content is read-only (`ADMIN` reviewers **cannot silently rewrite** student-consented prose; if changes are needed, `ADMIN` must issue `Request Revision` so the student edits and re-consents). |
| **BR-03** | **Who Can Approve Student-Generated Content** | **Only the owning `STUDENT`** can approve AI-generated/edited content and grant publishing consent (`AI_GENERATED` or `REVISION_REQUESTED` → `PENDING_REVIEW`). No Admin or automated process may bypass student content approval. |
| **BR-04** | **Who Can Approve Publication** | **Only an `ADMIN` (Moderator)** can approve a submission for publication (`PENDING_REVIEW` → `APPROVED`), publish an approved project (`APPROVED` → `PUBLISHED`), toggle `Featured Highlight` status, or execute an administrative takedown (`PUBLISHED` → `UNPUBLISHED`). Students cannot self-publish. |
| **BR-05** | **When Sensitive Information Is Detected** | **1.** Any `CRITICAL` text detection (emails, phones, personal/tax IDs, internal secrets, corporate names in `CORPORATE` cohorts, exact workplace currency figures) sets Privacy Risk to `HIGH` and **hard-blocks** the student from submitting to `PENDING_REVIEW` until every critical span is either masked via the masking tool or manually removed.<br>**2.** `WARNING` detections set Privacy Risk to `MEDIUM`, remain visible to both Student and Admin, and require Admin sign-off during review.<br>**3.** Submissions from `CORPORATE` cohorts default attribution to `ANONYMIZED_ORG` and carry minimum `MEDIUM` Privacy Risk so moderators always inspect screenshots carefully. |
| **BR-06** | **When a Project Is Rejected** | Transitioning to `REJECTED` requires a structured rejection category and written explanation from `ADMIN`. A `REJECTED` project is permanently excluded from the Public Showcase, awards **0 badges/points**, becomes immutable for audit integrity, and displays the rejection explanation in the student's Submission History. |
| **BR-07** | **When a Revision Is Requested** | Transitioning to `REVISION_REQUESTED` requires actionable moderator feedback. The submission returns to the student's editable queue with the moderator feedback pinned at the top. **Prior student consent is invalidated upon editing**: after making revisions, the student must re-scan privacy checks and explicitly **re-confirm consent** (logging a new consent version) to return to `PENDING_REVIEW`. |
| **BR-08** | **Public Gallery Eligibility** | A project appears in the Public Showcase gallery, search results, highlights, and public detail endpoints **if and only if**: (1) `status == PUBLISHED`, (2) a valid, non-withdrawn Student Consent record exists matching the current content revision, (3) `0` unresolved `CRITICAL` privacy detections exist, and (4) an `ADMIN` approval & publish audit record exists. Any project in `DRAFT`, `AI_GENERATED`, `PENDING_REVIEW`, `REVISION_REQUESTED`, `APPROVED`, `REJECTED`, or `UNPUBLISHED` returns `404` on public endpoints. |
| **BR-09** | **Quality-Gated Rewards** | Digital Showcase Badges and Showcase Points (`+100 pts` per published project) are granted **idempotently once per project** upon its **first** transition into `PUBLISHED` (never upon `DRAFT` or `PENDING_REVIEW`). Unpublishing revokes public badge link visibility without creating duplicate points on re-publish. |
| **BR-10** | **Static Visual Asset Safety** | Only static raster images (`PNG`, `JPG`, `WEBP`, ≤ 5 MB) are accepted. Raw analytical or dataset files (`.pbix`, `.xlsx`, `.csv`, `.parquet`, `.sql`, `.zip`) are rejected. Applied screenshot redactions flatten directly into the saved image bitmap before moderation. |

---

## 4. Formal Submission State Machine

### 4.1 State Definitions

| State Code | Display Label | Owner / Active Actor | Description |
| :--- | :--- | :--- | :--- |
| `DRAFT` | Draft | `STUDENT` | Raw project metadata, notes, and screenshots saved; AI output not yet generated. |
| `AI_GENERATED` | AI Draft Ready | `STUDENT` | Simulated AI generated narrative, titles, privacy scan, quality score & tips; awaiting student edits & explicit consent. |
| `PENDING_REVIEW` | Pending Admin Review | `ADMIN` | Student resolved critical privacy alerts, signed consent, and submitted to Moderation Queue. Content locked. |
| `REVISION_REQUESTED` | Revision Requested | `STUDENT` | Admin returned project with specific revision instructions. Content unlocked for student update & re-consent. |
| `APPROVED` | Approved (Ready to Publish) | `ADMIN` | Admin verified content quality, privacy safety, and consent validity; cleared for publication. |
| `PUBLISHED` | Published | `PUBLIC` / `ADMIN` / `STUDENT` | Live in Public Showcase (*"Góc sản phẩm học viên"*); badge & showcase points issued. |
| `REJECTED` | Rejected | Terminal (Audit Kept) | Admin permanently declined submission with documented policy/quality reason. |
| `UNPUBLISHED` | Unpublished | `ADMIN` | Previously published showcase removed from public gallery via Admin takedown or Student consent withdrawal. |

### 4.2 State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> DRAFT: Create / Save Raw Form (Student)
    DRAFT --> AI_GENERATED: Run Simulated AI Engine (Student)
    AI_GENERATED --> AI_GENERATED: Edit Content / Mask PII / Re-Score (Student)
    AI_GENERATED --> PENDING_REVIEW: Approve Content & Sign Consent (Student)
    PENDING_REVIEW --> DRAFT: Withdraw Submission (Student)
    PENDING_REVIEW --> APPROVED: Approve Submission (Admin)
    PENDING_REVIEW --> REVISION_REQUESTED: Request Revision + Feedback (Admin)
    PENDING_REVIEW --> REJECTED: Reject + Reason (Admin)
    REVISION_REQUESTED --> REVISION_REQUESTED: Edit / Mask / Re-Generate AI (Student)
    REVISION_REQUESTED --> PENDING_REVIEW: Re-Approve & Re-Sign Consent (Student)
    APPROVED --> PUBLISHED: Publish Project (Admin)
    APPROVED --> REVISION_REQUESTED: Return for Revision (Admin)
    PUBLISHED --> UNPUBLISHED: Takedown (Admin) or Withdraw Consent (Student)
    UNPUBLISHED --> APPROVED: Restore to Approved (Admin, if Student Consent active)
    REJECTED --> [*]
```

### 4.3 Valid State Transitions Matrix

| From State | Action / Trigger | Authorized Actor | Guard Conditions | Side Effects | To State |
| :--- | :--- | :--- | :--- | :--- | :--- |
| *(New)* | Save Draft | `STUDENT` | Valid course category + title/notes initiated | Create submission record & audit event | `DRAFT` |
| `DRAFT` | Generate with Simulated AI | `STUDENT` (Owner) | All 3 raw note prompts non-empty; ≥ 1 valid image | Run title, story, privacy scan, quality score & recommendations | `AI_GENERATED` |
| `AI_GENERATED` | Save Edits / Apply Mask / Re-Score | `STUDENT` (Owner) | Owning student | Re-compute privacy detections & quality score | `AI_GENERATED` |
| `AI_GENERATED` | Approve Content & Submit | `STUDENT` (Owner) | `0` unresolved `CRITICAL` privacy flags; ≥ 1 image; all 3 consent checkboxes `true` | Persist immutable Consent Record v1; lock editing; enqueue moderation | `PENDING_REVIEW` |
| `PENDING_REVIEW` | Withdraw Submission | `STUDENT` (Owner) | Owning student decides to pull back before decision | Unlock editing; mark prior consent superseded | `DRAFT` |
| `PENDING_REVIEW` | Approve Submission | `ADMIN` | Valid active consent record; `0` `CRITICAL` privacy flags | Log moderation approval & reviewer ID | `APPROVED` |
| `PENDING_REVIEW` | Request Revision | `ADMIN` | Non-empty revision category & feedback message | Attach feedback; unlock editing for owning student | `REVISION_REQUESTED` |
| `PENDING_REVIEW` | Reject Submission | `ADMIN` | Non-empty rejection category & reason | Lock permanently; record rejection audit event | `REJECTED` |
| `REVISION_REQUESTED` | Edit / Mask / Re-Run AI | `STUDENT` (Owner) | Owning student | Update working draft, privacy report & quality score | `REVISION_REQUESTED` |
| `REVISION_REQUESTED` | Re-Approve & Resubmit | `STUDENT` (Owner) | `0` unresolved `CRITICAL` flags; all 3 consent checkboxes re-checked | Persist incremented Consent Record v(N+1); lock editing | `PENDING_REVIEW` |
| `APPROVED` | Publish to Showcase | `ADMIN` | Active consent record verified | Set `published_at`, optional `is_highlighted`, issue Badge & Points (if first publish) | `PUBLISHED` |
| `APPROVED` | Return for Revision | `ADMIN` | Non-empty revision feedback | Unlock editing for student; require re-consent | `REVISION_REQUESTED` |
| `PUBLISHED` | Unpublish / Takedown | `ADMIN` or `STUDENT` (Owner) | Takedown reason (`ADMIN`) or Consent Withdrawal (`STUDENT`) | Remove immediately from Public Showcase; record audit log | `UNPUBLISHED` |
| `UNPUBLISHED` | Re-Verify & Restore | `ADMIN` | Consent was NOT withdrawn by student (i.e., admin-only temporary unpublish) | Return to `APPROVED` queue ready for re-publish | `APPROVED` |

### 4.4 Explicitly Invalid Transitions (Enforced by API & Domain Layer)

| Attempted Invalid Transition | Why It Is Forbidden | Expected System Response |
| :--- | :--- | :--- |
| `DRAFT` → `PENDING_REVIEW` | Skips Simulated AI privacy scanning and student review of final showcase format. | `409 Conflict` (`AI_GENERATION_REQUIRED`) |
| `DRAFT` → `APPROVED` or `PUBLISHED` | Bypasses AI privacy scan, mandatory student consent, and moderation review. | `409 Conflict` (`INVALID_STATE_TRANSITION`) |
| `AI_GENERATED` → `PENDING_REVIEW` (with unresolved `CRITICAL` PII or unchecked consent) | Violates zero-leak privacy rule (`BR-05`) and explicit student consent rule (`BR-03`). | `422 Unprocessable Entity` (`UNRESOLVED_CRITICAL_PRIVACY` / `CONSENT_REQUIRED`) |
| `AI_GENERATED` → `APPROVED` or `PUBLISHED` | Admin cannot approve or publish unconsented AI drafts directly. | `409 Conflict` (`STUDENT_CONSENT_REQUIRED`) |
| `PENDING_REVIEW` → `PUBLISHED` (skipping approval check) | Publication requires explicit moderation approval record (`APPROVED` milestone; UI `"Approve & Publish"` must execute & validate `APPROVED` guard first). | `409 Conflict` unless executed via atomic two-step `Approve` + `Publish` guard |
| `STUDENT` triggering `Approve`, `Publish`, `Reject`, or `Request Revision` | Role escalation violation (`BR-04`). | `403 Forbidden` (`ADMIN_ROLE_REQUIRED`) |
| `ADMIN` directly editing narrative text on `PENDING_REVIEW` / `APPROVED` / `PUBLISHED` | Invalidates what the student explicitly consented to publish (`BR-02`, `BR-03`). | `403 Forbidden` (`USE_REQUEST_REVISION_FLOW`) |
| `REJECTED` → *Any other state* | `REJECTED` is a terminal audit state (`BR-06`). Student must start a clean new submission if creating a new project. | `409 Conflict` (`TERMINAL_STATE`) |
| `UNPUBLISHED` (via Student Consent Withdrawal) → `APPROVED` / `PUBLISHED` by Admin | Admin cannot republish a project whose author revoked publishing consent. | `403 Forbidden` (`STUDENT_CONSENT_WITHDRAWN`) |

---

## 5. MVP Prioritization (MoSCoW)

Prioritization is calibrated for an **interview-ready functional prototype** that cleanly demonstrates business-to-software execution without speculative complexity.

### Must Have (Core Prototype Scope — Non-Negotiable for Interview Demo)
- **Top-Bar Demo Persona Switcher** (`Student Open`, `Student Corporate`, `Admin Moderator`, `Public Visitor`) + pre-seeded synthetic Vietnamese projects across all 8 workflow states.
- **Student Portal:** Student Dashboard summary, Guided Project Submission Form, Static Image Upload + Pre-Seeded Sample Picker (blocking `.pbix`/`.xlsx`/`.csv`), Submission History, Side-by-Side AI Content Review & Inline Editor, and Mandatory 3-Checkbox Student Consent Gate.
- **Simulated AI Engine (Local & Deterministic):** Grounded 4-section Case-Study Generator + Social Caption Generator, 3-Option Title Generator, Regex/Dictionary Privacy Detector (`CRITICAL` vs. `WARNING`), One-Click & Per-Token Sensitive Data Masking, 0–100 Content Quality Scorer, and Actionable Improvement Recommendations.
- **Visual Redaction:** Lightweight browser Canvas Blur/Mask Box tool saving flattened sanitized screenshots.
- **Admin Dashboard:** Submission Overview KPIs, Filterable Moderation Queue, Submission Detail Inspector (with Privacy Report & Consent Receipt), Approve / Reject / Request Revision / Publish / Unpublish workflows, and Moderation History Audit Log.
- **Public Showcase (*"Góc sản phẩm học viên"*):** Published-only Project Gallery, Keyword Search + Course/Domain/Highlight Filters, Course Categories tabs, Featured Project Highlights strip, Project Detail Page with Copy Link & Copy Social Caption, and Approval-Gated Digital Badge + Points issuance.

### Should Have (High-Value Polish Included Where Lightweight)
- **Admin Analytics View:** Pipeline funnel chart/bars, published breakdown by Course Category, approval rate, and total privacy flags prevented.
- **Atomic `"Approve & Publish"` Quick Action** (on `PENDING_REVIEW` detail screen alongside separate `"Approve"` and `"Publish"` actions) to streamline live moderation demos while logging both state transitions properly.
- **Corporate Cohort Guardrail Defaults:** Auto-defaulting `CORPORATE` submissions to `ANONYMIZED_ORG` attribution and `MEDIUM` minimum privacy scrutiny badge.
- **Raw Notes vs. Final Story Comparison Toggle** in Admin Submission Detail so moderators verify AI/student draft faithfulness rapidly.

### Could Have (Optional Stretch — Only If Zero Risk to Core Stability)
- Multi-tone social caption switcher (*LinkedIn Professional* vs. *Facebook Community* vs. *CV Portfolio Bullet*).
- Printable / downloadable Digital Showcase Badge card (`PNG` / share preview modal).
- Read-only *Corporate Cohort Outcome Digest* filter summarizing anonymized B2B training projects by cohort code.

### Won't Have (Explicitly Excluded from Prototype)
- Real external LLM or Vision OCR API integrations (OpenAI, Azure OpenAI, Claude, Gemini) — *violates assessment constraint*.
- External third-party integrations (Microsoft 365 Forms/SharePoint/Power Automate, LMS/CRM sync, OAuth/SSO login, SMTP/Zalo notifications, direct LinkedIn posting API) — *violates assessment constraint*.
- Live interactive Power BI `<iframe>` embeds or downloadable `.pbix` / `.xlsx` / `.csv` hosting — *severe data-leak surface*.
- Real monetary voucher checkout, e-commerce cart, or multi-level enterprise approval hierarchies.
