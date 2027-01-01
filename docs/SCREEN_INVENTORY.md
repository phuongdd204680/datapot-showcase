# Screen Inventory & Navigation Architecture — Datapot Showcase

- **Document ID:** `INV-DATAPOT-SHOWCASE-04`
- **Author Role:** Senior SaaS Product Designer & UX Architect
- **Companion Documents:** `docs/DESIGN_SYSTEM.md`, `docs/UI_UX_SPECIFICATION.md`, `docs/API_DESIGN.md`

---

## 1. Master Screen Inventory (15 Required Screens)

Every screen in **Datapot Showcase** maps to a deterministic route or view state, explicit API contracts, clear inbound entry points, and valid outbound paths—guaranteeing **zero dead-end screens**.

| Screen ID | Workspace | Screen Name | Next.js Route / View Pattern | Allowed Persona | Primary Backing APIs | Outbound Destinations (Exit Paths) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `SCR-STU-01` | Student Portal | **1. Student Dashboard** | `/student` | `STUDENT` | `GET /stats/student`, `GET /projects/mine` | `SCR-STU-02`, `SCR-STU-04`, `SCR-STU-05`, `SCR-STU-06`, `SCR-PUB-02` |
| `SCR-STU-02` | Student Portal | **2. New Project Submission** | `/student/new` (and `/student/submissions/[id]/intake` for `DRAFT`) | `STUDENT` | `POST /projects`, `PATCH /projects/{id}`, `POST /projects/{id}/images` | `SCR-STU-03` (Run AI), `SCR-STU-01` (Save Draft / Cancel) |
| `SCR-STU-03` | Student Portal | **3. Submission Processing Screen** | `/student/submissions/[id]/processing` | `STUDENT` | `POST /submissions/{id}/simulate-ai` | `SCR-STU-04` (Auto/Click on Success), `SCR-STU-02` (Retry / Edit Inputs on Error) |
| `SCR-STU-04` | Student Portal | **4. AI Simulation Results** | `/student/submissions/[id]/results` | `STUDENT` | `GET /projects/{id}`, `POST /submissions/{id}/privacy/mask` | `SCR-STU-05` (Open Content Editor & Consent), `SCR-STU-03` (Re-Run AI), `SCR-STU-01` |
| `SCR-STU-05` | Student Portal | **5. Student Content Editor (& Consent Gate)** | `/student/submissions/[id]/edit` | `STUDENT` | `PATCH /submissions/{id}/content`, `POST /privacy/mask`, `POST /privacy/scan`, `POST /approve-content` | `SCR-STU-06` (On Consent Submit), `SCR-STU-04` (View AI Summary), `SCR-STU-01` |
| `SCR-STU-06` | Student Portal | **6. Submission Status Page** | `/student/submissions/[id]` | `STUDENT` | `GET /projects/{id}`, `POST /submissions/{id}/withdraw` | `SCR-STU-05` (if `AI_GENERATED` or `REVISION_REQUESTED`), `SCR-PUB-02` (if `PUBLISHED`), `SCR-STU-02` (if `REJECTED` -> Start New), `SCR-STU-01` |
| `SCR-ADM-01` | Admin Dashboard | **1. Admin Overview** | `/admin` | `ADMIN` | `GET /stats/admin`, `GET /admin/submissions?limit=5` | `SCR-ADM-02` (Filtered Queue), `SCR-ADM-03` (Inspect Urgent Item), `SCR-ADM-06` |
| `SCR-ADM-02` | Admin Dashboard | **2. Moderation Queue** | `/admin/queue` | `ADMIN` | `GET /admin/submissions` | `SCR-ADM-03` (Inspect Row), `SCR-ADM-01`, `SCR-ADM-06` |
| `SCR-ADM-03` | Admin Dashboard | **3. Submission Detail** | `/admin/submissions/[id]` | `ADMIN` | `GET /admin/submissions/{id}` | `SCR-ADM-04` (Privacy Tab), `SCR-ADM-05` (Decision Drawer/Dialog), `SCR-PUB-02` (if `PUBLISHED`), `SCR-ADM-02` |
| `SCR-ADM-04` | Admin Dashboard | **4. Privacy Findings Inspector** | `/admin/submissions/[id]?tab=privacy` | `ADMIN` | `GET /admin/submissions/{id}`, `POST /submissions/{id}/privacy/scan` | `SCR-ADM-03` (Story & Visuals Tab), `SCR-ADM-05` (Request Revision / Approve), `SCR-ADM-02` |
| `SCR-ADM-05` | Admin Dashboard | **5. Approval / Rejection (& Publish) Interface** | `/admin/submissions/[id]` (Decision Panel & Action Modals) | `ADMIN` | `POST /approve`, `POST /request-revision`, `POST /reject`, `POST /publish`, `POST /unpublish` | `SCR-ADM-02` (Next Pending Item), `SCR-ADM-03` (Updated State Receipt), `SCR-PUB-02` (View Published Live) |
| `SCR-ADM-06` | Admin Dashboard | **6. Moderation History** | `/admin/history` | `ADMIN` | `GET /admin/moderation-history` | `SCR-ADM-03` (Open Audited Submission), `SCR-ADM-01`, `SCR-ADM-02` |
| `SCR-PUB-01` | Public Showcase | **1. Gallery Landing Page** | `/` | `ANY` (`PUBLIC`) | `GET /gallery/highlights`, `GET /gallery/courses`, `GET /gallery/projects` | `SCR-PUB-03` (Filter/Search), `SCR-PUB-02` (Open Project Card), `SCR-STU-01` (CTA: Share Your Project) |
| `SCR-PUB-02` | Public Showcase | **2. Project Detail Page** | `/showcase/[slug]` | `ANY` (`PUBLIC`) | `GET /gallery/projects/{slug}`, `GET /gallery/projects?course_code=...` | `SCR-PUB-01` (Back to Gallery), `SCR-PUB-03` (Click Course/Tag Pill), Related `SCR-PUB-02` Cards |
| `SCR-PUB-03` | Public Showcase | **3. Search and Filter Interface** | `/?q=...&course=...&domain=...&tag=...&featured=...` | `ANY` (`PUBLIC`) | `GET /gallery/projects` (query filtered) | `SCR-PUB-02` (Open Matching Project), `SCR-PUB-01` (Reset Filters to Full Gallery) |

---

## 2. User Navigation Architecture Diagrams

### 2.1 Global Cross-Workspace & Persona Switcher Navigation

```mermaid
flowchart TB
    TopNav["Global Sticky Header + Demo Persona Switcher"]

    TopNav -->|"Persona: Any / Public Visitor"| Pub["SCR-PUB-01: Public Showcase Landing (/)"]
    TopNav -->|"Persona: Student (Open or Corporate)"| Stu["SCR-STU-01: Student Dashboard (/student)"]
    TopNav -->|"Persona: Admin Moderator"| Adm["SCR-ADM-01: Admin Overview (/admin)"]

    Pub -->|"Click 'Submit Your Project' CTA\n(Prompts 1-click Persona Switch if Public)"| Stu
    Stu -->|"Click 'View Live Showcase' on PUBLISHED item"| PubDetail["SCR-PUB-02: Project Detail (/showcase/[slug])"]
    Adm -->|"Click 'View Live Page' after Publish"| PubDetail
    PubDetail -->|"Breadcrumb 'Back to Gallery'"| Pub
```

### 2.2 Student Portal Navigation Flow (Zero Dead Ends)

```mermaid
flowchart LR
    S1["SCR-STU-01\nStudent Dashboard\n(/student)"]
    S2["SCR-STU-02\nNew Project Submission\n(/student/new)"]
    S3["SCR-STU-03\nSubmission Processing\n(/submissions/[id]/processing)"]
    S4["SCR-STU-04\nAI Simulation Results\n(/submissions/[id]/results)"]
    S5["SCR-STU-05\nStudent Content Editor & Consent\n(/submissions/[id]/edit)"]
    S6["SCR-STU-06\nSubmission Status Page\n(/submissions/[id])"]
    P2["SCR-PUB-02\nPublic Project Detail\n(/showcase/[slug])"]

    S1 -->|"Primary CTA: Submit New Project\nor Resume DRAFT"| S2
    S2 -->|"Save Draft & Exit"| S1
    S2 -->|"Generate Draft with Simulated AI"| S3
    S3 -->|"Simulation Complete (<1s)"| S4
    S3 -->|"Validation/Upload Error: Back to Form"| S2
    S4 -->|"Review & Edit Content / Mask PII"| S5
    S4 -->|"Re-Run Simulation"| S3
    S5 -->|"Back to AI Diagnostic Summary"| S4
    S5 -->|"Approve Content & Sign Consent\n(-> PENDING_REVIEW)"| S6
    S1 -->|"Open REVISION_REQUESTED or AI_GENERATED"| S5
    S1 -->|"Open PENDING / APPROVED / PUBLISHED / REJECTED"| S6
    S6 -->|"If REVISION_REQUESTED: Edit & Fix"| S5
    S6 -->|"If PENDING_REVIEW: Withdraw to Draft"| S2
    S6 -->|"If PUBLISHED: View Public Page"| P2
    S6 -->|"If REJECTED / UNPUBLISHED: Start New Project\nor Return to Dashboard"| S1
```

### 2.3 Admin Dashboard Navigation Flow

```mermaid
flowchart LR
    A1["SCR-ADM-01\nAdmin Overview & Analytics\n(/admin)"]
    A2["SCR-ADM-02\nModeration Queue\n(/admin/queue)"]
    A3["SCR-ADM-03\nSubmission Detail Inspector\n(/admin/submissions/[id])"]
    A4["SCR-ADM-04\nPrivacy Findings Inspector\n(/admin/submissions/[id]?tab=privacy)"]
    A5["SCR-ADM-05\nApproval / Revision / Reject / Publish\n(Decision Panel & Modals)"]
    A6["SCR-ADM-06\nGlobal Moderation History\n(/admin/history)"]
    P2["SCR-PUB-02\nPublic Project Detail\n(/showcase/[slug])"]

    A1 -->|"Click KPI Filter Card or 'View Queue'"| A2
    A1 -->|"Click Urgent Submission"| A3
    A1 -->|"Open Audit Log"| A6
    A2 -->|"Inspect Submission"| A3
    A3 <-->|"Switch Content vs Privacy Tab"| A4
    A3 -->|"Take Moderation / Publish Action"| A5
    A4 -->|"Take Moderation Action"| A5
    A5 -->|"Decision Saved -> 'Review Next Pending'"| A2
    A5 -->|"Published -> 'View Live Showcase'"| P2
    A6 -->|"Click Submission Link"| A3
```

### 2.4 Public Showcase Discovery Loop

```mermaid
flowchart LR
    P1["SCR-PUB-01\nGallery Landing & Highlights\n(/)"]
    P3["SCR-PUB-03\nSearch & Multi-Facet Filter View\n(/?q=...&course=...)"]
    P2["SCR-PUB-02\nProject Detail Page\n(/showcase/[slug])"]

    P1 -->|"Enter Keyword / Pick Course Tab / Toggle Highlights"| P3
    P3 -->|"Clear All Filters"| P1
    P1 -->|"Click Highlight or Gallery Card"| P2
    P3 -->|"Click Filtered Result Card"| P2
    P2 -->|"Click Course Badge or Skill Chip"| P3
    P2 -->|"Click Related Project Card"| P2
    P2 -->|"Back to Showcase Gallery"| P1
```

---

## 3. Zero-Dead-End Verification Matrix

To guarantee that an evaluator or user never encounters a trapped screen during exploratory testing:

| Potential Edge State | Built-In Escape / Recovery Action |
| :--- | :--- |
| **Zero Search Results on Public Gallery (`SCR-PUB-03`)** | Renders `"Clear All Filters"` primary button + quick Course Category suggestion pills. |
| **Non-Existent or Unpublished Slug (`/showcase/draft-slug`)** | Renders branded `404 Project Not Available` card with `"Browse Published Projects"` button routing to `SCR-PUB-01`. |
| **Unauthorized Workspace URL (e.g., `Public Visitor` visits `/admin`)** | Renders clean **Role Access Banner** offering two instant actions: `"Switch Demo Persona to Admin Moderator"` (1 click) or `"Return to Public Showcase"`. |
| **Terminal `REJECTED` Submission (`SCR-STU-06`)** | Displays clear moderator explanation card alongside `"Submit a New Project"` (`SCR-STU-02`) and `"Back to Student Dashboard"` (`SCR-STU-01`). |
| **Admin Completes Last Item in Moderation Queue (`SCR-ADM-05`)** | Displays *"All pending submissions reviewed!"* banner with `"View Published Showcase"` (`SCR-PUB-01`) and `"Return to Admin Overview"` (`SCR-ADM-01`). |
| **Canvas Redaction Tool Opened by Mistake** | Includes `"Cancel (Keep Original Image)"`, `"Reset Boxes"`, and keyboard `Esc` close back to form/editor without data loss. |
