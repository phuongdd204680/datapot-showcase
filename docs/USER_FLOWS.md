# User Journeys & Workflow Flows — Datapot Showcase

- **Document ID:** `FLOWS-DATAPOT-SHOWCASE-02`
- **Author Role:** Senior Product Manager
- **Companion Documents:** `docs/PRD.md`, `docs/USER_STORIES.md`, `docs/ACCEPTANCE_CRITERIA.md`

---

## Overview of Core User Journeys

This document specifies the **six core user journeys** across the **Datapot Showcase** lifecycle, mapped directly to the formal submission state machine (`DRAFT` → `AI_GENERATED` → `PENDING_REVIEW` ↔ `REVISION_REQUESTED` → `APPROVED` → `PUBLISHED`) and optimized for a seamless 3–5 minute live technical interview walkthrough.

```mermaid
flowchart LR
    J1["Journey 1: Student Submits Project (DRAFT -> AI_GENERATED)"] --> J2["Journey 2: Student Sanitizes & Approves Content (AI_GENERATED -> PENDING_REVIEW)"]
    J2 --> J3["Journey 3: Admin Reviews Project (PENDING_REVIEW -> APPROVED / REJECTED)"]
    J2 --> J4["Journey 4: Admin Requests Revision Loop (PENDING_REVIEW -> REVISION_REQUESTED -> PENDING_REVIEW)"]
    J4 --> J3
    J3 --> J5["Journey 5: Admin Publishes Approved Project (APPROVED -> PUBLISHED)"]
    J5 --> J6["Journey 6: Public Visitor Discovers Projects (Public Showcase Gallery)"]
```

---

## Journey 1 — Student Submitting a Project

- **Primary Actor:** `STUDENT` (Open Class or Corporate Class persona)
- **Entry Point:** Student Portal → Student Dashboard → `"Submit New Project"` CTA
- **Target State Transition:** *(New)* → `DRAFT` → `AI_GENERATED`
- **Target Completion Time:** `< 2.5 minutes`

### Preconditions
- Active demo persona is set to a `STUDENT` account (e.g., *Nguyễn Minh Anh — Power BI Open Cohort* or *Trần Hoàng Nam — Fabric Corporate Cohort*).

### Step-by-Step Flow
1. **Initiate Submission:** Student clicks `"Submit New Project"` from the Student Dashboard.
2. **Select Project Context:**
   - Selects **Course Category** (e.g., `Power BI & Business Intelligence`).
   - Selects **Cohort Type** (`Open Class` or `Corporate Class`). If `Corporate Class` is chosen, the UI automatically pre-selects `Anonymized Organization` attribution and displays a friendly confidentiality reminder banner.
   - Selects **Industry Domain** (e.g., `Retail & E-Commerce`) and picks 2–4 **Tools & Techniques** chips (e.g., `DAX`, `Star Schema`, `Power Query`).
   - Declares **Data Origin** (`100% Synthetic / Public Dataset` vs. `Anonymized Workplace Scenario`).
3. **Enter Guided Rough Notes:** Student writes 2–4 informal bullet points or short sentences in each of the 3 guided prompts:
   - *Problem / Goal* (e.g., *"Theo dõi doanh thu 12 cửa hàng của Công ty TNHH Sao Việt, trước đây ghép file Excel mất 2 ngày/tuần..."*)
   - *Approach & Tools* (e.g., *"Chuẩn hóa dữ liệu bằng Power Query, thiết kế Star Schema 5 bảng chiều, viết DAX tính tăng trưởng YoY..."*)
   - *Key Insights / Learnings* (e.g., *"Phát hiện nhóm hàng FMCG tồn kho cao ở khu vực miền Trung, doanh thu quý đạt 48.5 tỷ VNĐ, liên hệ nam.tran@saoviet.vn..."*)
4. **Attach Project Screenshots:**
   - Student uploads 1–3 static screenshots (`PNG`/`JPG`/`WEBP`) **or** selects a synthetic dashboard screenshot from the *Demo Sample Picker*.
   - *(Optional at intake or during review)* Opens the **Canvas Blur/Mask Tool**, drags blur rectangles over a company logo or raw KPI number card on the screenshot, and clicks `"Apply Flattened Redaction"`.
5. **Save or Trigger AI Preparation:**
   - Clicking `"Save Draft"` persists the submission in `DRAFT` state inside Submission History.
   - Clicking `"Generate Showcase Draft with AI"` saves the raw inputs and invokes the local **Simulated AI Engine**.
6. **System Processing (Simulated AI Engine `< 1s`):**
   - Generates 3 selectable title options.
   - Synthesizes a structured 4-part case study + ready-to-share social caption grounded in the student's notes.
   - Runs **Privacy Detection**, flagging `"Công ty TNHH Sao Việt"` (`CORP_NAME`), `"48.5 tỷ VNĐ"` (`CORP_FINANCE`), and `"nam.tran@saoviet.vn"` (`PII_EMAIL`).
   - Calculates initial **Content Quality Score** (e.g., `78/100`) and generates targeted **Improvement Recommendations**.
   - Transitions state to `AI_GENERATED` and routes student directly to the **Content Review & Consent Workspace**.

### Alternate & Exception Paths
- **E1.1 — Blocked Raw Data File Upload:** Student attempts to drag-and-drop `sales_report.pbix` or `raw_data.xlsx`. System blocks upload immediately and displays: *"Vì lý do bảo mật dữ liệu, hệ thống chỉ nhận ảnh tĩnh (PNG/JPG/WEBP) và không nhận tệp dữ liệu gốc (.pbix, .xlsx, .csv)."*
- **E1.2 — Incomplete Required Notes:** Student clicks `"Generate Showcase Draft with AI"` with empty prompt fields or `0` images. System highlights missing fields inline and keeps submission in `DRAFT`.

---

## Journey 2 — Student Approving Generated Content

- **Primary Actor:** `STUDENT` (Submission Owner)
- **Entry Point:** Automatically after Journey 1, or via Student Portal → Submission History → `"Review & Approve Content"` on an `AI_GENERATED` item
- **Target State Transition:** `AI_GENERATED` → `PENDING_REVIEW`

### Preconditions
- Submission exists in `AI_GENERATED` state and belongs to the active `STUDENT`.

### Step-by-Step Flow
1. **Inspect Side-by-Side Workspace:** Student sees their original rough notes alongside the AI-structured showcase draft (`Executive Summary`, `Business Challenge`, `Technical Solution`, `Key Insights`, and `Social Share Caption`).
2. **Choose or Customize Title:** Student picks one of the 3 simulated AI title candidates (e.g., *"Chuẩn hóa Báo cáo Chuỗi Bán lẻ với Star Schema & DAX trên Power BI"*) or edits the title text inline.
3. **Resolve Privacy & Sensitive Data Detections:**
   - The right-hand **Privacy Guardrail Panel** shows Privacy Risk `HIGH` with 3 highlighted alerts (`nam.tran@saoviet.vn`, `Công ty TNHH Sao Việt`, `48.5 tỷ VNĐ`).
   - Notice at the bottom: `"Approve Content & Submit"` is disabled while `CRITICAL` alerts remain unresolved.
   - Student clicks **`"Mask All Sensitive Data"`** (or masks individual tokens and manually edits phrasing).
   - System replaces sensitive tokens deterministically (`"[Email cá nhân đã ẩn]"`, `"[Doanh nghiệp Bán lẻ]"`, `"[Số liệu kinh doanh đã chuẩn hóa]"`) and re-runs the local privacy & quality evaluator.
   - Privacy Risk drops to `LOW` (or `MEDIUM` for Corporate cohorts with `0` critical items), and the **Content Quality Score** rises from `78/100` to `93/100 (Showcase Ready)`.
4. **Apply Content Improvement Recommendations & Visual Check:**
   - Student reviews any remaining recommendations (e.g., adds a sentence explaining decision impact) and verifies that uploaded screenshots have sensitive areas blurred/flattened.
   - Confirms desired **Public Attribution Mode** (`Full Name & Role` vs. `Anonymize Organization`).
5. **Grant Explicit Publishing Consent:**
   - Student checks all 3 mandatory consent checkboxes (IP Ownership & Revocable Display License, Sensitive Data Sanitization Confirmation, Exact Draft & Visual Approval).
6. **Submit for Moderation:**
   - Student clicks **`"Approve Content & Submit for Review"`**.
   - System records an immutable timestamped **Consent Record (v1)** tied to the current content snapshot, locks student editing, transitions submission to `PENDING_REVIEW`, and displays confirmation in Submission History.

```mermaid
sequenceDiagram
    actor Student
    participant UI as Student Review UI
    participant AI as Simulated AI Engine
    participant API as Backend Domain Service

    Student->>UI: Open AI_GENERATED submission
    UI-->>Student: Show AI draft, Quality Score (78/100) & 3 CRITICAL privacy alerts
    Student->>UI: Click "Mask All Sensitive Data" & refine insights paragraph
    UI->>AI: Re-evaluate masked text & rubric score
    AI-->>UI: 0 CRITICAL alerts, Risk = LOW, Quality Score = 93/100
    Student->>UI: Check 3 Consent Checkboxes & click "Approve Content & Submit"
    UI->>API: POST /submissions/{id}/submit-for-review (consent payload)
    API-->>UI: Persist Consent v1, lock edits, state -> PENDING_REVIEW
```

### Alternate & Exception Paths
- **E2.1 — Unresolved Critical Privacy Alert:** If student leaves an email address or exact corporate revenue unmasked in the text, the submit endpoint rejects with `422` and scrolls directly to the highlighted red token.
- **E2.2 — Student Withdraws Before Admin Review:** While still in `PENDING_REVIEW`, if the student realizes they forgot a screenshot, they can click `"Withdraw to Draft"` (`PENDING_REVIEW` → `DRAFT`), unlocking edits and superseding Consent v1.

---

## Journey 3 — Admin Reviewing a Project

- **Primary Actor:** `ADMIN` (Moderator representing TA / Marketing / Platform Admin)
- **Entry Point:** Admin Dashboard → Submission Overview / Moderation Queue
- **Target State Transition:** `PENDING_REVIEW` → `APPROVED` *(or `PENDING_REVIEW` → `REJECTED`)*

### Preconditions
- Active demo persona is switched to `ADMIN`.
- At least one submission exists in `PENDING_REVIEW`.

### Step-by-Step Flow
1. **Triage Queue:** Admin views the **Submission Overview** KPI cards (e.g., `3 Pending Review`, `1 High/Medium Risk`) and filters the **Moderation Queue** to `Status = PENDING_REVIEW`.
2. **Open Submission Detail Inspector:** Admin clicks on the submitted project to open the full review view.
3. **Verify Governance & Content Quality:**
   - **Content & Visuals Check:** Reviews structured narrative, tags (`Power BI`, `DAX`, `Star Schema`), and zooms into attached screenshots to confirm no company logos or unblurred confidential tables appear.
   - **Raw vs. Final Check:** Toggles `"Compare Original Student Notes"` to verify the AI-polished story faithfully represents what the student actually built without fabricated claims.
   - **Privacy & Quality Panel:** Confirms `0` `CRITICAL` flags, inspects any `WARNING` flags or `CORPORATE` cohort notice, and checks the `93/100` Quality Score breakdown.
   - **Consent Receipt Verification:** Verifies the green **Student Consent Verified** badge showing consenting student name, timestamp, attribution mode, and consent version.
4. **Record Approval Decision:**
   - Admin optionally enters an internal review note (e.g., *"Verified Power BI K42 capstone; clean synthetic/masked visuals; strong Star Schema explanation."*) and clicks **`"Approve Submission"`**.
   - System transitions state from `PENDING_REVIEW` → `APPROVED`, appends an immutable entry to **Moderation History**, and makes publishing controls available.

### Alternate & Exception Paths
- **E3.1 — Rejecting a Non-Compliant / Spam Submission (`PENDING_REVIEW` → `REJECTED`):**
  - If a submission is spam, plagiarized, or violates corporate policy irreparably, Admin clicks **`"Reject"`**, selects a mandatory category (e.g., `Spam / Low Effort` or `Confidentiality Policy Violation`), enters a clear explanation, and confirms.
  - Submission moves permanently to `REJECTED`, awards `0` badges/points, never enters the Public Showcase, and displays the reason in the student's Submission History.

---

## Journey 4 — Admin Requesting Revisions (& Student Resubmission Loop)

- **Primary Actor:** `ADMIN` → `STUDENT`
- **Entry Point:** Admin Dashboard → Submission Detail (`PENDING_REVIEW` or `APPROVED`)
- **Target State Transition:** `PENDING_REVIEW` → `REVISION_REQUESTED` → *(Student edits & re-consents)* → `PENDING_REVIEW`

### Preconditions
- Submission is in `PENDING_REVIEW` (or `APPROVED` prior to publishing), and Admin spots a fixable issue (e.g., top-right corner of Screenshot 2 still shows an internal department code, or insight section needs 1 clearer takeaway).

### Step-by-Step Flow
1. **Admin Issues Revision Request:**
   - Inside Submission Detail, Admin clicks **`"Request Revision"`**.
   - Selects a structured **Revision Category** (e.g., `Visual Privacy / Screenshot Masking Needed` or `Clarify Technical / Business Insight`).
   - Enters specific, constructive instructions (e.g., *"Bài viết rất tốt! Bạn vui lòng dùng công cụ che ảnh để làm mờ góc phải trên của ảnh chụp Dashboard số 2 (còn tên phòng ban nội bộ) rồi xác nhận gửi lại nhé."*).
   - Confirms action. System transitions submission to `REVISION_REQUESTED`, logs the moderation event, and unlocks editing for the owning student.
2. **Student Receives Feedback & Edits:**
   - Switching persona back to `STUDENT`, the **Student Dashboard** displays an amber action alert: *"1 dự án cần chỉnh sửa theo góp ý của Quản trị viên"*.
   - Student opens the submission; the Admin's revision note appears pinned at the top of the **Content Review & Editing** screen.
   - Student opens Screenshot 2 in the **Canvas Blur Tool**, masks the top-right corner, saves the flattened image, and optionally refines the narrative text.
3. **Mandatory Re-Scan & Consent Re-Confirmation:**
   - Because the submission was modified after Consent v1, all 3 consent checkboxes are reset.
   - System re-validates privacy detections (`0 CRITICAL`) and updates the Quality Score.
   - Student re-checks the 3 consent boxes and clicks **`"Re-Approve & Resubmit for Review"`**.
   - System records **Consent Record (v2)**, locks edits, and transitions `REVISION_REQUESTED` → `PENDING_REVIEW` for rapid Admin re-review.

```mermaid
sequenceDiagram
    actor Admin
    participant API as Backend Service
    actor Student

    Admin->>API: Request Revision (reason + actionable note)
    API-->>Student: State -> REVISION_REQUESTED (unlock edits, pin feedback)
    Student->>API: Apply screenshot blur mask & update text
    Student->>API: Re-check 3 Consent boxes & Resubmit
    API-->>Admin: Persist Consent v2, lock edits, State -> PENDING_REVIEW
```

---

## Journey 5 — Admin Publishing an Approved Project

- **Primary Actor:** `ADMIN`
- **Entry Point:** Admin Dashboard → Moderation Queue (`Status = APPROVED`) → Submission Detail *(or direct atomic `"Approve & Publish"` workflow from `PENDING_REVIEW`)*
- **Target State Transition:** `APPROVED` → `PUBLISHED`

### Preconditions
- Submission is in `APPROVED` state with a verified active Student Consent record and `0` critical privacy alerts.

### Step-by-Step Flow
1. **Configure Showcase Placement:**
   - Admin opens the `APPROVED` submission detail view.
   - Reviews final card preview (thumbnail, Course Category badge, Attribution formatting).
   - Optionally toggles **`"Feature in Project Highlights"`** (`is_highlighted = true`) if the project is an exemplar capstone worthy of the top Hall of Fame spotlight.
2. **Execute Publication:**
   - Admin clicks **`"Publish to Public Showcase"`**.
3. **System Publication & Recognition Side Effects:**
   - Transitions state from `APPROVED` → `PUBLISHED` and stamps `published_at`.
   - Appends `PUBLISHED` event to **Moderation History** and updates **Admin Analytics** counters.
   - **Idempotent Recognition Trigger:** Issues the course-specific **Datapot Showcase Digital Badge** (e.g., *Power BI Showcase Builder*) and credits `+100 Showcase Points` to the student's profile (awarded once on initial publication).
   - Exposes the project immediately in the **Public Showcase (*"Góc sản phẩm học viên"*)**.

### Alternate & Exception Paths
- **E5.1 — Post-Publication Takedown / Unpublish (`PUBLISHED` → `UNPUBLISHED`):**
  - If an enterprise HR contact or the student later requests removal (or the student clicks `"Withdraw Consent & Unpublish"` from Submission History), the system immediately transitions `PUBLISHED` → `UNPUBLISHED`, removes the project from all public gallery/detail endpoints within `0 ms`, and records the takedown reason in Moderation History.

---

## Journey 6 — Public Visitor Discovering Projects

- **Primary Actor:** `PUBLIC` Visitor (Prospective Student, Alumni Peer, or Corporate HR / L&D Representative)
- **Entry Point:** Public Showcase Landing Page (`/showcase` — *"Góc sản phẩm học viên"*)
- **State Constraint:** Strict read-only access to **`PUBLISHED` projects only**

### Preconditions
- No authentication required (accessible under `Public Visitor` persona or any logged-in role).
- Seed dataset / newly published flow contains `PUBLISHED` projects across Datapot's course tracks.

### Step-by-Step Flow
1. **Explore Project Highlights:**
   - Visitor lands on *"Góc sản phẩm học viên"* and immediately sees the **Project Highlights** strip (*"Sản phẩm học viên tiêu biểu"*) showcasing featured exemplars across Power BI, Microsoft Fabric, and AI & Copilot.
2. **Filter by Course Category & Search:**
   - Visitor clicks a **Course Category** tab (e.g., `Microsoft Fabric` or `Power BI`).
   - Optionally filters by **Industry Domain** (e.g., `Retail & E-Commerce`) or types `"Star Schema"` / `"Copilot"` into the **Search Bar**.
   - Gallery updates instantaneously (`< 300 ms`), showing matching `PUBLISHED` cards while strictly excluding all `DRAFT`, `AI_GENERATED`, `PENDING_REVIEW`, `REVISION_REQUESTED`, `APPROVED`, `REJECTED`, and `UNPUBLISHED` records.
3. **Inspect Project Detail Page:**
   - Visitor clicks a project card to open its dedicated **Project Detail Page**.
   - Reviews sanitized dashboard screenshots in the image viewer, reads the structured story (*Business Challenge*, *Technical Solution & Tools*, *Key Insights*), sees the student's **Datapot Showcase Digital Badge**, and notices clean corporate anonymization where applicable (e.g., *"Học viên Khóa Doanh nghiệp · Ngành Tài chính — Ngân hàng"*).
4. **Share Portfolio / Social Proof:**
   - Visitor (or returning student author) clicks **`"Copy Project Link"`** or **`"Copy Social Share Caption"`** to share the verified showcase URL externally.

---

## Recommended 4-Minute Technical Interview Demo Script

To showcase the entire product smoothly during a technical interview without dead air:
1. **`0:00–0:45` — Public Showcase Discovery (Journey 6):** Start on *"Góc sản phẩm học viên"* showing pre-seeded published Power BI, Fabric, and AI & Copilot projects, category tabs, highlights, and sanitized case studies.
2. **`0:45–2:15` — Student Submission & Simulated AI Guardrails (Journeys 1 & 2):** Switch persona to `Student (Corporate/Open)`, pick a synthetic dashboard sample + paste 3 raw bullets containing a synthetic company name, VND revenue figure, and email. Run Simulated AI (`< 1s`), show automatic Privacy Detection blocking raw submission, click `"Mask All Sensitive Data"` + apply a quick screenshot blur box, watch Quality Score climb to `90+`, check the 3 Consent boxes, and submit (`PENDING_REVIEW`).
3. **`2:15–3:15` — Admin Moderation, Revision Option & Publication (Journeys 3, 4 & 5):** Switch persona to `Admin`, inspect Moderation Queue & Analytics, briefly show a `REVISION_REQUESTED` example, open the newly submitted project, verify the Privacy Report & Student Consent Receipt, toggle `"Highlight"`, and Approve + Publish (`PUBLISHED`).
4. **`3:15–4:00` — Closed-Loop Verification:** Confirm the Student Dashboard now reflects the newly awarded **Digital Showcase Badge** + `+100 Showcase Points`, and click straight into the live Public Showcase page to view the published project and copy the generated social post.
