# Formal Acceptance Criteria & Verification Suite — Datapot Showcase

- **Document ID:** `AC-DATAPOT-SHOWCASE-02`
- **Author Role:** Senior Product Manager
- **Verification Format:** `Given / When / Then` (Directly mappable to automated API/E2E tests & live interview verification)
- **Companion Documents:** `docs/PRD.md`, `docs/USER_STORIES.md`, `docs/USER_FLOWS.md`

---

## 1. Module A — Student Portal Acceptance Criteria

### `AC-STU-01` — Student Dashboard Metrics & Recognition Accuracy (`US-STU-01`, `BR-09`)
- **Scenario 1.1: Accurate Personal Counters & Approval-Gated Badges**
  - **Given** `Student A` owns 1 `DRAFT`, 1 `REVISION_REQUESTED`, 1 `PENDING_REVIEW`, and 2 `PUBLISHED` projects
  - **When** `Student A` loads the Student Dashboard
  - **Then** `Total Submissions` displays `5`, `Action Required` displays `2`, `Published Projects` displays `2`, `Showcase Points` displays `200`, and only badges corresponding to the `2 PUBLISHED` projects are unlocked.

### `AC-STU-02` — Project Submission Form & Corporate Cohort Defaults (`US-STU-02`, `BR-01`, `BR-05`)
- **Scenario 2.1: Corporate Cohort Attribution Defaulting**
  - **Given** an active `STUDENT` opens the Project Submission Form
  - **When** the student selects `Cohort Type = CORPORATE`
  - **Then** `Public Attribution Mode` automatically defaults to `ANONYMIZED_ORG` and displays a corporate data-safety notice.
- **Scenario 2.2: Non-Student Role Cannot Create Submission**
  - **Given** the active persona is `PUBLIC` or `ADMIN`
  - **When** a `POST /api/submissions` request is sent
  - **Then** the backend rejects the request with `403 Forbidden`.

### `AC-STU-03` — Image Upload Guardrails & Rasterized Visual Redaction (`US-STU-03`, `BR-10`)
- **Scenario 3.1: Static Image Accepted**
  - **Given** a student is editing a `DRAFT` or `REVISION_REQUESTED` submission
  - **When** the student uploads a `PNG`, `JPG`, or `WEBP` file `≤ 5 MB` (or picks a synthetic demo sample screenshot)
  - **Then** the image is stored and previewed cleanly on the submission.
- **Scenario 3.2: Raw Analytical & Dataset Files Hard-Blocked**
  - **Given** a student attempts to upload a file ending in `.pbix`, `.xlsx`, `.xls`, `.csv`, `.parquet`, `.sql`, or `.zip` (or spoofed non-image MIME type)
  - **When** the upload is validated by UI and backend API
  - **Then** the upload is rejected with `400/422 Unsupported Media Type` and no file is written to storage.
- **Scenario 3.3: Flattened Screenshot Redaction**
  - **Given** a student draws a redaction/blur rectangle over region `(x, y, w, h)` on a screenshot and saves
  - **When** the sanitized image is retrieved via URL
  - **Then** the underlying pixels inside `(x, y, w, h)` are permanently obscured in the raster bitmap (not merely covered by a CSS overlay).

### `AC-STU-04` — Submission History Isolation (`US-STU-04`)
- **Scenario 4.1: Strict Owner Scoping**
  - **Given** `Student A` owns 3 submissions and `Student B` owns 2 submissions
  - **When** `Student A` queries their Submission History
  - **Then** only `Student A`'s 3 submissions are returned, including full moderator revision notes on `REVISION_REQUESTED` items.

### `AC-STU-05` — Content Review & State-Based Edit Locking (`US-STU-05`, `BR-02`)
- **Scenario 5.1: Editable in Student-Controlled States**
  - **Given** `Student A` owns a submission in `AI_GENERATED` or `REVISION_REQUESTED`
  - **When** `Student A` edits the title, narrative sections, or social caption and saves
  - **Then** the updated text is persisted and privacy/quality scores recalculate immediately.
- **Scenario 5.2: Locked Once Submitted or Decided**
  - **Given** a submission is in `PENDING_REVIEW`, `APPROVED`, `PUBLISHED`, or `REJECTED`
  - **When** `Student A` (or `ADMIN`) sends a content-edit `PUT/PATCH` request to modify story prose
  - **Then** the backend rejects the edit with `403/409` (`CONTENT_LOCKED_IN_CURRENT_STATE`).

### `AC-STU-06` — Mandatory Student Consent & Critical Privacy Gate (`US-STU-06`, `BR-03`, `BR-05`, `BR-07`)
- **Scenario 6.1: Submission Blocked When Critical Privacy Flag Remains**
  - **Given** an `AI_GENERATED` submission still contains an unmasked email (`nam@saoviet.vn`) or `CRITICAL` corporate figure (`48.5 tỷ VNĐ` in a `CORPORATE` cohort)
  - **When** the student checks all 3 consent boxes and attempts to submit for moderation
  - **Then** submission is rejected with `422 Unprocessable Entity` (`UNRESOLVED_CRITICAL_PRIVACY`) and state remains `AI_GENERATED`.
- **Scenario 6.2: Submission Blocked Without All 3 Consent Checkboxes**
  - **Given** an `AI_GENERATED` submission has `0` `CRITICAL` privacy alerts, but ≥ 1 of the 3 consent checkboxes is `false`
  - **When** the student attempts to submit for moderation
  - **Then** submission is rejected with `422 Unprocessable Entity` (`CONSENT_REQUIRED`).
- **Scenario 6.3: Valid Consent Records Versioned Snapshot**
  - **Given** an `AI_GENERATED` submission has `0` `CRITICAL` alerts, ≥ 1 image, and all 3 consent flags `true`
  - **When** the student clicks `"Approve Content & Submit for Review"`
  - **Then** state transitions to `PENDING_REVIEW`, an immutable `ConsentRecord` (`version = 1`, timestamp, attribution mode) is saved, and editing locks.
- **Scenario 6.4: Revision Invalidates Prior Consent & Increments Version**
  - **Given** a submission in `REVISION_REQUESTED` had prior `ConsentRecord (version = 1)`
  - **When** the student edits content and resubmits with all 3 consent checkboxes re-confirmed
  - **Then** a new `ConsentRecord (version = 2)` is created and state moves to `PENDING_REVIEW`.

### `AC-STU-07` — Student Withdrawal & Self-Service Unpublish (`US-STU-07`, `BR-08`)
- **Scenario 7.1: Withdraw Consent on Published Showcase**
  - **Given** `Student A` owns a `PUBLISHED` project
  - **When** `Student A` invokes `"Withdraw Consent & Unpublish"`
  - **Then** state transitions immediately to `UNPUBLISHED`, public showcase endpoints stop returning the project, and `ADMIN` cannot restore/republish it without new student consent.

---

## 2. Module B — Simulated AI Engine Acceptance Criteria

### `AC-AI-01` & `AC-AI-02` — Deterministic Content & Title Simulation (`US-AI-01`, `US-AI-02`)
- **Scenario 2.1: Offline Determinism & Grounded Output**
  - **Given** identical raw student notes, `Course Category = POWER_BI`, `Industry Domain = Retail`, and tags `["DAX", "Star Schema"]` with network completely disconnected
  - **When** the Simulated AI Engine runs twice
  - **Then** both invocations complete in `< 1 second`, produce identical 3 title candidates, identical 4 structured narrative sections, and an identical social caption—containing **no fabricated numbers** absent from the input notes.

### `AC-AI-03` & `AC-AI-04` — Privacy Detection & Sensitive Data Masking (`US-AI-03`, `US-AI-04`, `BR-05`)
- **Scenario 2.2: Accurate Multi-Category Sensitive Token Detection**
  - **Given** input text containing `"Công ty TNHH Sao Việt đạt doanh thu 142.5 tỷ VNĐ, liên hệ minh.le@saoviet.com.vn hoặc 0909123456, MST 0312345678"` under `Cohort Type = CORPORATE`
  - **When** the Privacy Detector scans the text
  - **Then** it flags `Công ty TNHH Sao Việt` (`CORP_NAME`, `CRITICAL`), `142.5 tỷ VNĐ` (`CORP_FINANCE`, `CRITICAL`), `minh.le@saoviet.com.vn` (`PII_EMAIL`, `CRITICAL`), `0909123456` (`PII_PHONE`, `CRITICAL`), and `MST 0312345678` (`PII_ID`, `CRITICAL`), setting aggregate Privacy Risk to `HIGH`.
- **Scenario 2.3: One-Click Mask All Clears Critical Alerts**
  - **Given** the submission from Scenario 2.2
  - **When** the student executes `"Mask All Sensitive Data"`
  - **Then** every detected critical token is replaced by its deterministic Vietnamese placeholder (`[Doanh nghiệp cùng ngành]`, `[Số liệu kinh doanh đã chuẩn hóa]`, `[Email cá nhân đã ẩn]`, `[SĐT đã ẩn]`, `[Mã định danh đã ẩn]`), and re-scanning yields `0` `CRITICAL` detections.

### `AC-AI-05` — Content Quality Scoring & Recommendations (`US-AI-05`)
- **Scenario 2.4: Rubric Sensitivity to Improvements**
  - **Given** a terse draft with 1 tool tag, short notes, and 2 unresolved `CRITICAL` privacy alerts scores `< 65/100` and lists specific improvement recommendations
  - **When** the student adds concrete technical & insight details, selects 3 tool tags, and masks all privacy alerts
  - **Then** re-scoring deterministically increases the Content Quality Score to `≥ 80/100 (Showcase Ready)` and removes the resolved recommendation items.

---

## 3. Module C — Admin Dashboard Acceptance Criteria

### `AC-ADM-01` & `AC-ADM-02` — Queue Triage & Governance Inspection (`US-ADM-01`, `US-ADM-02`)
- **Scenario 3.1: Queue Filtering & Consent Receipt Visibility**
  - **Given** `ADMIN` opens the Admin Dashboard
  - **When** `ADMIN` filters Moderation Queue by `Status = PENDING_REVIEW` and `Cohort Type = CORPORATE` and opens a submission
  - **Then** only matching items appear, and the Submission Detail screen displays the Privacy Scan summary, Quality Score breakdown, Raw-vs-Edited comparison, and verified Student Consent Receipt.

### `AC-ADM-03` — Moderation Actions & Mandatory Feedback Validation (`US-ADM-03`, `BR-04`, `BR-06`, `BR-07`)
- **Scenario 3.2: Request Revision Requires Actionable Feedback**
  - **Given** `ADMIN` reviews a `PENDING_REVIEW` submission
  - **When** `ADMIN` attempts `"Request Revision"` with an empty feedback message
  - **Then** the request fails validation (`422`); when valid category + feedback are supplied, state transitions to `REVISION_REQUESTED` and unlocks editing for the student.
- **Scenario 3.3: Reject Requires Reason & Locks Permanently**
  - **Given** `ADMIN` rejects a `PENDING_REVIEW` submission with category `Spam / Off-Topic` and reason `"Nội dung không liên quan khóa học"`
  - **When** the decision is saved
  - **Then** state transitions to `REJECTED`, `0` points/badges are awarded, and any subsequent attempt to transition out of `REJECTED` returns `409 Conflict`.

### `AC-ADM-04` — Publication, Highlights, Idempotent Rewards & Takedown (`US-ADM-04`, `BR-04`, `BR-08`, `BR-09`)
- **Scenario 3.4: Publishing Issues Badge Once (Idempotency)**
  - **Given** an `APPROVED` project owned by `Student A` (`0` points initially)
  - **When** `ADMIN` enables `"Feature in Project Highlights"` and clicks `"Publish"` (`APPROVED` → `PUBLISHED`)
  - **Then** the project appears immediately in Public Showcase & Project Highlights, and `Student A` receives `1` Digital Badge and `+100` Showcase Points.
  - **And when** `ADMIN` temporarily unpublishes (`PUBLISHED` → `UNPUBLISHED`) and later restores & republishes (`UNPUBLISHED` → `APPROVED` → `PUBLISHED`)
  - **Then** `Student A`'s points from that project remain `100` (never duplicated to `200`).

### `AC-ADM-05` & `AC-ADM-06` — Audit Trail & Analytics (`US-ADM-05`, `US-ADM-06`)
- **Scenario 3.5: Complete Chronological Audit Log**
  - **Given** a project moved `DRAFT` → `AI_GENERATED` → `PENDING_REVIEW` → `REVISION_REQUESTED` → `PENDING_REVIEW` → `APPROVED` → `PUBLISHED`
  - **When** `ADMIN` views Moderation History
  - **Then** all 7 ordered events appear with accurate `actor`, `from_state`, `to_state`, `note`, and `timestamp`, and Admin Analytics funnel totals match exact database counts.

---

## 4. Module D — Public Showcase Acceptance Criteria

### `AC-PUB-01`, `AC-PUB-02` & `AC-PUB-03` — Public Visibility Invariant & Discovery (`US-PUB-01`–`03`, `BR-08`)
- **Scenario 4.1: Strict Non-Published Exclusion Invariant (Critical Security Check)**
  - **Given** the database contains projects in all 8 states: `DRAFT`, `AI_GENERATED`, `PENDING_REVIEW`, `REVISION_REQUESTED`, `APPROVED`, `PUBLISHED`, `REJECTED`, and `UNPUBLISHED`
  - **When** an unauthenticated `PUBLIC` visitor calls `GET /api/showcase/projects` (with or without search/filter queries) or requests `GET /api/showcase/projects/{id}`
  - **Then** gallery responses include **100% `PUBLISHED` items and 0 non-published items**, and direct detail requests for any non-`PUBLISHED` ID return `404 Not Found`.
- **Scenario 4.2: Attribution Anonymization Respected Publicly**
  - **Given** a `PUBLISHED` project was consented with `Public Attribution Mode = ANONYMIZED_ORG`
  - **When** rendered on the Public Showcase card and detail page
  - **Then** no employer/company name is exposed in author metadata or API response payload.
- **Scenario 4.3: Combinable Category, Highlight & Keyword Search**
  - **Given** published projects exist across `POWER_BI`, `FABRIC`, `AI_COPILOT`, and `DATA_ANALYTICS`
  - **When** a visitor selects `Course Category = FABRIC` and searches `"Lakehouse"`
  - **Then** only `PUBLISHED` Microsoft Fabric projects matching `"Lakehouse"` are displayed, and clicking `"Project Highlights"` filters strictly to `is_highlighted == true` items.

---

## 5. Formal State Machine Guard Verification Matrix

| Test ID | Current State | Attempted Action | Actor | Expected HTTP / Domain Result |
| :--- | :--- | :--- | :--- | :--- |
| `AC-SM-01` | `DRAFT` | Submit directly to `PENDING_REVIEW` | `STUDENT` | **Blocked (`409`)** — Must run Simulated AI & privacy scan first |
| `AC-SM-02` | `DRAFT` | Publish directly to `PUBLISHED` | `ADMIN` | **Blocked (`409`)** — Invalid state transition |
| `AC-SM-03` | `AI_GENERATED` | Approve or Publish without Student Consent | `ADMIN` | **Blocked (`409`)** — Student consent required |
| `AC-SM-04` | `PENDING_REVIEW` | Approve / Publish own submission | `STUDENT` | **Blocked (`403`)** — Admin role required |
| `AC-SM-05` | `PENDING_REVIEW` | Edit narrative prose directly | `ADMIN` | **Blocked (`403`)** — Must use `Request Revision` |
| `AC-SM-06` | `REJECTED` | Transition to `DRAFT`, `APPROVED`, or `PUBLISHED` | `STUDENT` / `ADMIN` | **Blocked (`409`)** — Terminal state |
| `AC-SM-07` | `UNPUBLISHED` *(Consent Withdrawn)* | Restore / Republish | `ADMIN` | **Blocked (`403`)** — Student revoked publishing consent |
