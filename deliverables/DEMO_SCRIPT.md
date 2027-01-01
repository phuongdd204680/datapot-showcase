# Demo Presentation Script — Datapot Showcase (3–5 Minutes)

> **Presenter Note:** All AI features in this prototype run on a **100% offline, deterministic rule- and template-based simulator** (`engine: "rule-based"`, `version: "1.0"`, flagged `simulation: true`). All courses, learner profiles, company names (`Công ty TNHH Sao Việt`, `An Phát Logistics`), projects, and dashboard screenshots are **synthetic demo data**.

---

## Pre-Demo Checklist (30 seconds before presenting)

1. Confirm the app is running at `http://localhost:3000` (and backend API at `http://localhost:8000/api/v1/health`).
2. *(Optional)* Reset to the pristine synthetic baseline if needed:
   - Docker: `docker compose exec backend python -m app.seed.seed_data --reset`
   - Local venv: `python -m app.seed.seed_data --reset`
3. Start with **Demo Persona:** `Public Visitor` on `http://localhost:3000` (shows 3 seeded published projects).

---

## 1. Introduce the Business Problem (0:00 – 0:35)

**Screen:** `http://localhost:3000` (*Góc sản phẩm học viên* — Public Visitor)

**Talking Points:**
- "Datapot learners across Power BI, Microsoft Fabric, AI & Copilot, and Data Analytics build strong projects during class — both in open cohorts and corporate training."
- "Yet very few share them publicly. Four blockers cause this: learners don't know where to post, writing a case study takes effort, corporate learners worry about leaking company data, and there is little visible recognition. Meanwhile, Datapot's team collects, edits, and requests publishing permission manually."
- "We built **Datapot Showcase** to turn a few lines of notes and a screenshot into a privacy-checked, consent-backed, moderated public showcase."
- "For transparency: this prototype uses **simulated AI** (a deterministic offline Python engine) and **100% synthetic data**, with a **Demo Persona Switcher** in the top navbar so we can walk through all three roles without login friction."

---

## 2. Show Student Project Submission (0:35 – 1:15)

**Actions:**
1. Open the **Demo Persona** dropdown in the navbar and select **Trần Hoàng Nam** (`student-corp-01`, Corporate Cohort · `FAB-DN-08`).
2. Navigate to `/student`, then click **New Project** (`/student/new`).
3. Note that corporate learners automatically default to `ANONYMIZED_ORG` public attribution.
4. Select course **AI & Copilot** (or **Power BI**), enter industry & tools, and either click **Fill Synthetic Demo Notes** or paste synthetic corporate notes containing intentional sensitive items:
   - Problem: `Xây dựng trợ lý AI cho Công ty TNHH Sao Việt để tra cứu quy trình nội bộ nhanh chóng.`
   - Approach: `Tích hợp pipeline kiểm thử với cấu hình api key: demo-secret-key-987654 và tài liệu chuẩn hóa.`
   - Insights: `Giảm thời gian tìm kiếm chính sách; liên hệ demo.learner@acme-corp.vn hoặc 0987654321 để trao đổi.`
5. Attach a synthetic sample screenshot (or upload a static PNG/JPG/WEBP ≤ 5 MB). Point out that raw analytical files (`.pbix`, `.xlsx`, `.csv`, `.svg`) are blocked server-side and client-side, and demonstrate the **Mask / Redact Sensitive Regions** HTML5 Canvas modal if time permits (exports a permanently flattened PNG).

**Talking Points:**
- "A learner only writes three short guided notes — problem, approach, and insights — instead of a full blog post."
- "Raw BI/Excel files are blocked by design; only static raster screenshots are accepted, and learners can blur sensitive regions right in the browser."

---

## 3. Demonstrate Simulated AI Content Generation (1:15 – 1:50)

**Actions:**
1. Click **Generate Showcase Draft with Simulated AI**.
2. Observe the 4-step processing view (`/student/submissions/[id]/processing` — *Simulated AI Engine — Preparing Draft*).
3. Click **View AI Simulation Results** (`/student/submissions/[id]/results`), then **Open Content Editor & Approve** (`/student/submissions/[id]/edit`).

**Talking Points:**
- "The deterministic Python simulator generates **3 title candidates**, a **4-section Vietnamese case study** (executive summary, challenge, solution, insights), a **social caption**, and a **0–100 quality score** with actionable coaching tips."
- "Notice the simulator stays grounded in the student's notes without inventing unstated metrics, and every response is explicitly tagged as `simulation: true`."

---

## 4. Show Privacy Detection and Masking (1:50 – 2:30)

**Screen:** `/student/submissions/[id]/edit` (*Content Editor & Student Consent Gate*)

**Actions:**
1. Point to the **Privacy Guardrails** sidebar showing **4 CRITICAL findings**:
   - `PII_EMAIL` (`demo.learner@acme-corp.vn`)
   - `PII_PHONE` (`0987654321`)
   - `CORP_SECRET` (`api key: demo-secret-key-987654`)
   - `CORP_NAME` (`Công ty TNHH Sao Việt` — elevated to `CRITICAL` because this is a corporate cohort learner)
2. Scroll to **Student Publishing Consent Gate** and show that **Approve Content & Submit for Moderation** is **blocked** while critical findings remain open.
3. Click **Mask All Sensitive Data** in the Privacy Guardrails sidebar.
4. Show that all 4 findings switch to `MASKED`, placeholders appear in the proposed public text (`[Email cá nhân đã ẩn]`, `[SĐT đã ẩn]`, `[Thông tin bí mật nội bộ đã gỡ]`, `[Doanh nghiệp cùng ngành]`), the quality score increases, and the consent gate unlocks.

**Talking Points:**
- "Corporate submissions receive stricter privacy severity automatically. As long as any critical finding is open, both the UI and backend API (`422 UNRESOLVED_CRITICAL_PRIVACY_FINDINGS`) refuse consent submission."
- "One click masks all detected items in the public draft while keeping the student's private raw notes intact for reference."

---

## 5. Demonstrate Student Approval & Consent (2:30 – 3:00)

**Screen:** `/student/submissions/[id]/edit`

**Actions:**
1. Optionally tweak the title or a sentence to show the student has full editorial control.
2. Confirm **Public Attribution Mode** (`ANONYMIZED_ORG`).
3. Check all 3 mandatory consent checkboxes (IP ownership, data sanitized, publishing permission).
4. Click **Approve Content & Submit for Moderation**.
5. Show the status changes to `PENDING_REVIEW` and **Consent v1** is recorded with a **SHA-256 content hash**.

**Talking Points:**
- "Consent is cryptographically bound to the exact SHA-256 hash of the approved text. If content changes later — for example during a revision cycle — the student must re-sign a new consent version."

---

## 6. Switch to Admin Dashboard (3:00 – 3:30)

**Actions:**
1. Switch **Demo Persona** to **Lê Thu Hà** (`admin-mod-01`, Moderator).
2. Open `/admin` (KPI overview) and navigate to **Moderation Queue** (`/admin/queue`).
3. Click the newly submitted project to open the **Moderation Inspector** (`/admin/submissions/[id]`).
4. Click the **Privacy Findings & Audit** tab (and **Compare Original Raw vs. Final Masked** if desired) and point out the **Verified Consent Receipt** card (version, attribution mode, timestamp, SHA-256 hash).

**Talking Points:**
- "Moderators get a single view of the proposed content, resolved privacy audit trail, and verified consent receipt."
- "By design, admins **cannot** directly edit a student's prose (`403 ADMIN_CONTENT_EDIT_FORBIDDEN`). If changes are needed, they click **Request Revision...**, which returns the draft to the student to edit and re-sign Consent v2."

---

## 7. Approve and Publish the Project (3:30 – 3:55)

**Actions:**
1. Click **Approve & Publish...** (or **Approve Only** followed by **Publish to Public Showcase...**).
2. Toggle **Featured Highlight** on and add a brief moderation note.
3. Confirm publication. Point out the status transitions to `PUBLISHED`, an audit entry is logged in `/admin/history`, and the learner is awarded **+100 points** and the course **Digital Badge** (idempotently, once per project).

---

## 8. Show the Public Gallery (3:55 – 4:25)

**Actions:**
1. Switch **Demo Persona** back to **Public Visitor**.
2. Open `http://localhost:3000`.
3. Show that the published gallery count increased (3 → 4) and the new project appears in **Featured Highlights** and the filterable gallery.
4. Open the project detail page (`/showcase/[slug]`).
5. Confirm:
   - The employer name is masked (`ANONYMIZED_ORG`).
   - None of the raw notes, email (`demo.learner@acme-corp.vn`), phone (`0987654321`), or fake API key (`demo-secret-key-987654`) appear anywhere.
   - Unpublished projects (`DRAFT`, `PENDING_REVIEW`, `REVISION_REQUESTED`, `REJECTED`, `UNPUBLISHED`) never appear in the gallery.

---

## 9. Explain Architecture & Engineering Decisions (4:25 – 5:00)

**Talking Points:**
- **Modular Monolith:** Next.js 14 (TypeScript strict) + FastAPI (Python 3.12, Pydantic v2, SQLAlchemy 2.0, Alembic) + PostgreSQL 16 (9 normalized tables), packaged with Docker Compose.
- **Enforced Governance:** An 8-state server-side state machine (`T01`–`T15`), strict role/ownership guards, EXIF-stripped magic-byte image validation, and authorized file serving (`/api/v1/files/{filename}`).
- **Production Readiness Path (Not Yet Built):** Because the simulator and storage sit behind clean Python service boundaries, moving to production means swapping in a real LLM adapter (e.g., Azure OpenAI), Microsoft Entra ID SSO (demo auth is already hard-blocked when `APP_ENV=production`), cloud object storage, and notification webhooks — without rewriting the core workflow or database schema.

---

## Quick Q&A Cheat Sheet

| Question | Honest Answer |
| :--- | :--- |
| Is this calling OpenAI / Claude / Copilot? | No. The prototype uses a 100% offline deterministic rule- and template-based Python simulator (`simulation: true`). |
| Is the data real? | No. All courses, learners, companies, notes, and screenshots are synthetic. |
| What if a student changes their mind after publishing? | They can withdraw consent (`POST /withdraw`), immediately moving the project to `UNPUBLISHED` and removing it from the public gallery (`404`). |
| Can an admin publish without consent? | No. Both the state machine and service layer reject publication (`409`) without an active consent receipt whose SHA-256 hash matches the current content. |
| What tests exist? | 74 automated backend tests (`pytest`, 59 unit + 15 integration/regression on SQLite), `ruff` lint, and Next.js `typecheck` + `lint` + `build`. Docker Compose was verified statically because Docker is not installed on the dev host. |
