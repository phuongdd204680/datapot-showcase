# UI/UX Specification — Datapot Showcase

- **Document ID:** `UIUX-DATAPOT-SHOWCASE-04`
- **Author Role:** Senior SaaS Product Designer & UX Architect
- **Target Stack:** Next.js (App Router) + TypeScript + Tailwind CSS + `shadcn/ui`
- **Companion Documents:** `docs/DESIGN_SYSTEM.md`, `docs/SCREEN_INVENTORY.md`, `docs/PRD.md`, `docs/API_DESIGN.md`

---

## 1. Global UX & Interaction Principles

1. **Every Button Maps to a Deterministic Domain Action:** No decorative or placeholder controls exist. Every interactive element triggers a documented route navigation, filter state update, canvas mutation, or `/api/v1/*` endpoint call.
2. **Zero Dead-End Guarantee:** Every screen—including empty galleries, terminal `REJECTED` views, `404` unpublished lookups, and unauthorized role states—provides an explicit primary recovery or next-step button.
3. **Transparent Governance Hierarchy:** Privacy Risk (`LOW / MEDIUM / HIGH`), Workflow Status (`DRAFT`..`PUBLISHED`), and Student Consent status (`Verified v1/v2`) use consistent color-coded semantic badges so students and admins never misread publishing readiness.
4. **WCAG 2.1 AA & Keyboard Precision:** Full tab-order navigation, `Esc`-dismissible modals with focus restoration, `aria-live="polite"` announcements on masking/toast updates, and visible `2px` brand-blue focus rings throughout.

---

## 2. Module A — Student Portal Screens

### `SCR-STU-01` — Student Dashboard (`/student`)
- **Purpose:** Give the active student immediate visibility into submission progress, urgent required actions (moderator revision requests or unsubmitted AI drafts), earned Digital Showcase Badges, Showcase Points, and a frictionless entry point to submit a new project.
- **Layout:** `max-w-7xl` workspace canvas (`bg-slate-50`). Top header row with learner greeting, cohort badge (`Open Class` / `Corporate Class`), and primary CTA; 4-column KPI summary row; conditional amber Action Required banner; 2-column split below (`8 cols` Submission History table + `4 cols` Earned Badges & Points Milestone card).
- **Components:** `PageHeader`, 4x `KpiStatCard` (*Total Submissions*, *Action Required*, *Published Showcases*, *Showcase Points*), `ActionRequiredAlertBanner`, `SubmissionHistoryTable` (status badge, privacy risk pill, quality score badge, contextual row action button), `RecognitionShelfCard` (unlocked course badges + progress bar toward next 300-pt course voucher milestone).
- **Primary Actions:**
  - `"Submit New Project"` (`Primary` blue button → navigates to `SCR-STU-02` `/student/new`).
  - Contextual row primary link on actionable items: `"Fix Revision"` / `"Review AI Draft"` (`→ SCR-STU-05`).
- **Secondary Actions:**
  - Filter Submission History by status pill (`All`, `Action Required`, `In Moderation`, `Published`).
  - `"View Status"` (`→ SCR-STU-06`), `"View Live Page"` on `PUBLISHED` rows (`→ SCR-PUB-02`), `"Continue Draft"` (`→ SCR-STU-02`).
- **Empty States:** When the student has `0` submissions, renders a clean bordered card: *"Bạn chưa có dự án nào trên Góc sản phẩm học viên"* with 3 brief value bullets (*AI hỗ trợ viết bài trong 30 giây · Tự động rà soát dữ liệu nhạy cảm · Nhận Huy hiệu số Datapot*) and a `"Submit Your First Project"` primary button. Earned Badges card shows muted locked badge outlines with *"Được cấp ngay khi dự án đầu tiên được duyệt đăng"*.
- **Loading States:** 4 pulsing `slate-100` KPI card skeletons + 4 table row shimmer bars (`h-13`), preserving exact layout height to prevent layout shift (`CLS = 0`).
- **Error States:** Inline error card inside table container if `GET /projects/mine` fails (*"Không thể tải danh sách dự án"*) with `"Retry"` button; if active persona is `PUBLIC` or `ADMIN`, renders a clean Role Guard Card offering 1-click `"Switch to Student Demo Persona"` or `"Back to Public Showcase"`.
- **Responsive Behavior:** Desktop (`≥ 1024px`): 4 KPI columns + `8/4` main/recognition split. Tablet (`768–1023px`): `2x2` KPI grid + stacked full-width table above Recognition card. Mobile (`< 768px`): `2x2` compact KPIs + Submission History rows convert into stacked mobile cards keeping title, status badge, and primary action button visible without horizontal pinch-zooming.

---

### `SCR-STU-02` — New Project Submission (`/student/new`)
- **Purpose:** Capture raw student project context, 3 short guided bullet prompts, sensitivity/attribution preferences, and static sanitized screenshots in under 3 minutes without writer's block.
- **Layout:** Centered `max-w-4xl` single-column stepped form card (`bg-white border-slate-200 rounded-xl p-6`) with clear section dividers (*1. Course & Context*, *2. Guided Project Notes*, *3. Screenshots & Redaction*, *4. Data Origin & Attribution*) and a sticky bottom action bar.
- **Components:** `BreadcrumbBackLink` (`← Student Dashboard`), `CourseCategoryRadioCards` (4 visual cards: *Power BI*, *Microsoft Fabric*, *AI & Copilot*, *Data Analytics*), `CohortTypeToggle` (`OPEN` vs. `CORPORATE` with auto-triggered blue confidentiality info callout), `IndustryDomainSelect`, `ToolsTagMultiPicker` (1–6 selectable chips), 3x `GuidedNoteTextarea` with live character counters and example hint placeholders, `StaticImageDropzone` + `SyntheticSamplePicker` (4 one-click demo screenshots) + `ImageRedactionCanvasModal` (`"Mask Sensitive Regions"` button on each attached thumbnail), `AttributionRadioGroup` (`FULL_PROFILE` vs. `ANONYMIZED_ORG`).
- **Primary Actions:**
  - `"Generate Showcase Draft with Simulated AI"` (`AI Accent` purple button → saves project/images and transitions to `SCR-STU-03` `/student/submissions/[id]/processing`).
- **Secondary Actions:**
  - `"Save as Draft"` (`Secondary` white button → saves `DRAFT` via `POST/PATCH /projects` and returns to `SCR-STU-01` with toast confirmation).
  - `"Pick Demo Sample Screenshot"` (1-click attaches synthetic dashboard `PNG` for rapid live demo).
  - `"Blur / Mask Image Regions"` (opens Canvas Redaction Modal on any attached image, flattening redaction boxes permanently into the saved `PNG`).
  - `"Cancel"` (`Ghost` button with dirty-form discard confirmation dialog → `SCR-STU-01`).
- **Empty States:** Image upload zone displays crisp dropzone prompt listing allowed formats (`PNG, JPG, WEBP ≤ 5 MB · Max 3 images`) alongside 4 visual thumbnails of pre-seeded synthetic dashboards ready to attach in 1 click.
- **Loading States:** Button inline spinner (`"Saving Draft..."` / `"Uploading Sanitized Image..."`) locking duplicate clicks while keeping entered text intact.
- **Error States:**
  - **Blocked Raw Data File Toast & Inline Alert:** Uploading `.pbix`, `.xlsx`, `.csv`, `.parquet`, `.svg`, or `.zip` triggers immediate red alert banner explaining why raw datasets are blocked for corporate data protection.
  - **Field Validation:** Inline red helper messages beneath missing required fields (`< 20` chars in guided notes, `0` tags, or `0` images when clicking `"Generate with Simulated AI"`), auto-scrolling to the first invalid control.
- **Responsive Behavior:** Desktop/Tablet (`≥ 768px`): `2x2` Course Category selector grid, 2-column metadata selects, horizontal sticky action footer. Mobile (`< 768px`): Single-column stacked inputs, full-width stacked footer buttons, touch-enabled rectangle drag inside Canvas Redaction Modal.

---

### `SCR-STU-03` — Submission Processing Screen (`/student/submissions/[id]/processing`)
- **Purpose:** Execute `POST /api/v1/submissions/{id}/simulate-ai` and communicate clearly to the student (and interview audience) the 4 deterministic local pipeline checks being performed—without artificial multi-second waiting or opaque black-box spinners.
- **Layout:** Centered `max-w-xl` vertical diagnostic card (`my-16 bg-white border-slate-200 rounded-xl p-8`) with calm enterprise progress checklist and deterministic status indicators.
- **Components:** `PipelineHeader` (*"Simulated AI Engine — Preparing Showcase Draft"* + subtle purple `Offline Rule Engine v1` pill), 4-step `DeterministicStepChecklist`:
  1. *Synthesizing 4-part case study & social caption from guided notes*
  2. *Generating 3 multi-angle showcase title candidates*
  3. *Scanning PII & corporate confidentiality patterns*
  4. *Calculating 0–100 content quality score & coaching tips*
  Plus `CompletionActionFooter`.
- **Primary Actions:**
  - Automatic transition (`~700 ms` visual step completion after `< 50 ms` backend response) **plus** explicit `"View AI Simulation Results →"` (`Primary` button → `SCR-STU-04`) so users/automated tests never hang if auto-redirect is paused.
- **Secondary Actions:**
  - `"Back to Edit Raw Notes"` (`Ghost` link → `SCR-STU-02`, visible if simulation fails or user cancels).
- **Empty States:** Not applicable (always tied to an active `submission_id`; invalid ID shows clean `"Submission Not Found"` card linking back to `SCR-STU-01`).
- **Loading States:** Active step shows crisp blue spinner icon; completed steps flip to emerald checkmarks; pending steps show muted slate circles (zero pulsing neon animations).
- **Error States:** If `POST /simulate-ai` returns `409/422/500` (e.g., missing screenshot or short raw note), marks current step with red alert icon, displays exact server error message, and presents `"Retry Simulation"` (`Primary`) and `"Return to Submission Form"` (`Secondary` → `SCR-STU-02`).
- **Responsive Behavior:** Centered compact card adapting cleanly from `576px` desktop width down to full-width `mx-4 p-5` on mobile viewports.

---

### `SCR-STU-04` — AI Simulation Results (`/student/submissions/[id]/results`)
- **Purpose:** Give the student a high-signal executive diagnostic summary of what the Simulated AI Engine generated—highlighting detected privacy risks, initial quality score, title options, and coaching recommendations—before diving into line-by-line editing and consent signing.
- **Layout:** `max-w-6xl` dashboard layout: Top breadcrumb & status header (`AI_GENERATED` purple badge); 3-column diagnostic summary row (*Quality Score Ring Card*, *Privacy Risk & Detections Card*, *Generated Assets Summary Card*); below that, a 2-column preview (`7 cols` Generated Case-Study & Title Candidates preview + `5 cols` Detected Privacy Findings & Improvement Recommendations checklist) with prominent `"Proceed to Content Editor & Consent"` footer/header CTA.
- **Components:** `QualityScoreGaugeCard` (`0–100` numeric ring + 5 dimension mini-bars), `PrivacyRiskSummaryCard` (`LOW / MEDIUM / HIGH` badge + open `CRITICAL` vs. `WARNING` counts + quick `"Auto-Mask All Critical Findings"` purple button), `TitleCandidatesPreviewCard` (3 generated titles), `RecommendationsChecklistCard`, `ReadOnlyDraftPreviewAccordion`.
- **Primary Actions:**
  - `"Open Content Editor & Approve"` (`Primary` blue button → `SCR-STU-05` `/student/submissions/[id]/edit`).
- **Secondary Actions:**
  - `"Mask All Sensitive Data Now"` (`AI Accent` purple button → runs `POST /privacy/mask` right from the diagnostic card, updating Privacy Risk and Quality Score live).
  - `"Re-Run Simulated AI"` (`Secondary` button with confirmation dialog → `SCR-STU-03`).
  - `"Edit Original Raw Notes"` (`Ghost` button → `SCR-STU-02`) and `"Save & Return to Dashboard"` (`→ SCR-STU-01`).
- **Empty States:** When `0` privacy findings are detected, the Privacy Findings panel renders an emerald verification banner: *"Không phát hiện thông tin cá nhân (PII) hay số liệu mật doanh nghiệp trong văn bản."* When Quality Score `≥ 90` with `0` recommendations, renders *"Nội dung đạt chuẩn Showcase Ready!"*
- **Loading States:** Skeleton cards for the 3 diagnostic tiles + inline button loading indicator during one-click `"Mask All"`.
- **Error States:** Dismissible top error alert banner if masking or fetch fails, with `"Retry"` action.
- **Responsive Behavior:** Desktop (`≥ 1024px`): 3-column top diagnostic row + `7/5` lower split. Tablet/Mobile (`< 1024px`): Single-column vertical stack placing Privacy Risk & Quality Score first, followed by sticky bottom `"Open Content Editor & Approve"` CTA bar.

---

### `SCR-STU-05` — Student Content Editor (& Consent Gate) (`/student/submissions/[id]/edit`)
- **Purpose:** Empower the student to compare raw notes against the AI draft, edit every word freely, resolve sensitive text/image findings, verify attribution, and sign the mandatory 3-checkbox publishing & IP consent gate (`AI_GENERATED` or `REVISION_REQUESTED` → `PENDING_REVIEW`).
- **Layout:** `max-w-7xl` 12-column split workspace:
  - **Top Context Bar:** Breadcrumb, current status badge, `"Save Changes"` indicator, and conditional amber **Moderator Revision Feedback Banner** (pinned prominently whenever `status == REVISION_REQUESTED`).
  - **Left/Center Main Column (`8 cols`):** Collapsible *"Original Raw Notes"* reference drawer/accordion; **Title Candidate Picker & Custom Title Input**; 4 structured editable `<Textarea>` sections (*Executive Summary*, *Business Challenge*, *Technical Solution*, *Key Insights*); editable *Social Share Caption*; **Attached Screenshots Strip** with `"Mask / Blur Regions"` trigger; and anchored **Student Publishing Consent Card** at the bottom.
  - **Right Sticky Guardrail Sidebar (`4 cols`):** Live **Privacy Findings Panel** (`CRITICAL` red items & `WARNING` amber items with per-item `"Mask"` and `"Mask All"` buttons) + **Content Quality Score & Coaching Card** (`"Re-Scan & Re-Score"` button).
- **Components:** `ModeratorFeedbackCallout` (when `REVISION_REQUESTED`), `RawNotesReferenceCollapsible`, `TitleCandidateRadioList`, `SectionEditorCard`, `ScreenshotThumbnailStrip` + `ImageRedactionCanvasModal`, `PrivacyGuardrailSidebar`, `QualityRubricSidebar`, `StudentConsentGateCard` (Attribution mode selector + 3 mandatory checkboxes + dynamic readiness checklist showing why submit is locked if any `CRITICAL` finding remains).
- **Primary Actions:**
  - `"Approve Content & Submit for Moderation"` (`Primary` blue button; labeled `"Re-Approve & Resubmit for Moderation"` in `REVISION_REQUESTED` → calls `POST /approve-content` and routes to `SCR-STU-06`).
- **Secondary Actions:**
  - `"Mask All Sensitive Data"` (`AI Accent` purple button) & individual `"Mask"` buttons on each finding.
  - `"Save Edits & Re-Score"` (`Secondary` button → `PATCH /submissions/{id}/content`, refreshing `content_hash`, privacy findings, and quality score).
  - `"Mask / Blur Screenshot"` (opens Canvas Redaction Modal).
  - `"View AI Diagnostic Summary"` (`→ SCR-STU-04`) and `"Back to Dashboard"` (`→ SCR-STU-01`).
- **Empty States:** Privacy sidebar displays clean emerald `"0 Open Privacy Alerts — Ready for Consent"` state once all findings are masked/cleared.
- **Loading States:** Non-blocking `"Re-scanning privacy & quality..."` badge on sidebar header during save/mask calls; submit button locks with `"Recording Consent Receipt..."` spinner during `POST /approve-content`.
- **Error States:**
  - If student attempts submission with unresolved `CRITICAL` findings (or after typing a new email/revenue figure before re-scanning), highlights the offending field in red, scrolls to the Privacy Sidebar alert, and displays explicit remediation guidance.
  - If submission is already locked (`PENDING_REVIEW`, `APPROVED`, `PUBLISHED`, `REJECTED`), automatically redirects cleanly to `SCR-STU-06` (read-only Submission Status Page) with an informational notice.
- **Responsive Behavior:** Desktop (`≥ 1024px`): Side-by-side `8/4` editor + sticky guardrail sidebar. Tablet/Mobile (`< 1024px`): Guardrail summary collapses into a sticky top/bottom bar showing `Privacy Risk Badge + Quality Score` that expands a slide-over `Sheet` for one-tap masking, followed by full-width editor sections and the Consent Gate card.

---

### `SCR-STU-06` — Submission Status Page (`/student/submissions/[id]`)
- **Purpose:** Serve as the authoritative lifecycle tracker and receipt view for any student submission (`PENDING_REVIEW`, `REVISION_REQUESTED`, `APPROVED`, `PUBLISHED`, `REJECTED`, `UNPUBLISHED`), ensuring total transparency and self-service withdrawal/sharing controls.
- **Layout:** `max-w-5xl` two-zone layout: Top **Lifecycle Stepper Card** (*1. Draft & AI Prep → 2. Student Consent Signed → 3. Admin Moderation → 4. Published & Badge Issued*) + **Contextual State Callout Banner**; below, `7/5` split with Read-Only Submitted Showcase Preview (`7 cols`) and **Consent Receipt +Earned Badge + Moderation Timeline** (`5 cols`).
- **Components:** `LifecycleProgressStepper`, `StateCalloutBanner` (tailored per status: blue SLA notice for `PENDING_REVIEW`; amber moderator instructions + `"Edit & Fix Now"` CTA for `REVISION_REQUESTED`; emerald celebration + Digital Badge card + share buttons for `PUBLISHED`; red policy explanation card for `REJECTED`), `ReadOnlyStoryAndScreenshotsCard`, `VerifiedConsentReceiptCard` (version, timestamp, attribution mode, SHA-256 hash), `SubmissionTimelineList`.
- **Primary Actions (Contextual by State):**
  - `PUBLISHED`: `"View Live Public Showcase Page"` (`Primary` → `SCR-PUB-02`) + `"Copy Ready-to-Share Social Post"`.
  - `REVISION_REQUESTED` / `AI_GENERATED`: `"Open Editor to Update & Re-Consent"` (`Primary` → `SCR-STU-05`).
  - `DRAFT`: `"Continue Submission"` (`Primary` → `SCR-STU-02`).
  - `PENDING_REVIEW` / `APPROVED` / `REJECTED` / `UNPUBLISHED`: `"Back to Student Dashboard"` (`Primary` → `SCR-STU-01`).
- **Secondary Actions:**
  - `PENDING_REVIEW`: `"Withdraw Submission to Draft"` (confirmation dialog → `POST /withdraw` → unlocks `SCR-STU-02`).
  - `PUBLISHED`: `"Copy Portfolio Link"` and `"Withdraw Consent & Request Unpublish"` (destructive confirmation dialog → `POST /withdraw` → transitions immediately to `UNPUBLISHED`).
  - `REJECTED` / `UNPUBLISHED`: `"Start a New Project Submission"` (`Secondary` → `SCR-STU-02`).
- **Empty States:** Prior to admin review (`PENDING_REVIEW`), Moderation Feedback block shows *"Đang chờ Quản trị viên Datapot kiểm duyệt (thời gian phản hồi mục tiêu ≤ 48 giờ làm việc)."*
- **Loading States:** Stepper bar skeleton + content block skeletons.
- **Error States:** `403` (not owner) or `404` renders clean card with `"Return to Your Student Dashboard"` (`→ SCR-STU-01`).
- **Responsive Behavior:** Horizontal 4-step progress stepper on `≥ 640px` converts into a compact vertical stepper on `< 640px`; `7/5` content/receipt grid stacks cleanly into a single column on mobile.

---

## 3. Module C — Admin Dashboard Screens

### `SCR-ADM-01` — Admin Overview (`/admin`)
- **Purpose:** Provide moderators and product/marketing leads with an immediate command center summarizing queue health, high-risk privacy items needing scrutiny, pipeline funnel conversion, and course-category publishing analytics.
- **Layout:** `max-w-7xl` dashboard grid: Admin sub-navigation bar (`Overview`, `Moderation Queue`, `Moderation History`); 5-card KPI row (*Pending Review*, *Approved Ready to Publish*, *Revision Requested*, *Published Showcases*, *High/Medium Risk Pending*); middle 2-column analytics section (`7 cols` Pipeline Funnel horizontal bar chart + `5 cols` Published by Course Category & Governance Health metrics); bottom `"Oldest Pending Review (Action Needed)"` preview table (top 5 items).
- **Components:** `AdminSubNavTabs`, 5x `ClickableKpiFilterCard` (clicking any KPI navigates directly to `SCR-ADM-02` pre-filtered to that slice), `SubmissionFunnelChartCard` (pure CSS/SVG clean horizontal progress bars—no bloated chart library overhead needed), `CourseBreakdownCard`, `GovernanceSafetyMetricsStrip` (*Approval Rate %*, *Avg Quality Score*, *Total Sensitive Findings Masked*), `UrgentQueuePreviewTable`.
- **Primary Actions:**
  - `"Open Moderation Queue (N Pending)"` (`Primary` blue button → `SCR-ADM-02` pre-filtered to `PENDING_REVIEW`).
  - `"Inspect"` button on any urgent pending row (`→ SCR-ADM-03`).
- **Secondary Actions:**
  - Clickable KPI cards filtering into `SCR-ADM-02`, `"View Full Moderation History"` (`→ SCR-ADM-06`), `"View Live Public Showcase"` (`→ SCR-PUB-01`).
- **Empty States:** When `Pending Review == 0`, the Urgent Queue card displays an emerald inbox-zero state: *"Tất cả bài gửi đang chờ đã được xử lý!"* with `"Browse Approved / Published Items"` (`→ SCR-ADM-02`).
- **Loading States:** 5 KPI skeletons + funnel bar skeletons + 5-row table skeleton.
- **Error States:** API failure alert banner with `"Reload Overview"`; non-`ADMIN` persona sees clean Role Guard card offering 1-click `"Switch Demo Persona to Admin Moderator"`.
- **Responsive Behavior:** Desktop (`≥ 1024px`): 5-column KPI strip + `7/5` analytics row. Tablet (`768–1023px`): `3+2` KPI wrap + stacked analytics cards. Mobile (`< 768px`): `2-column` KPI grid + horizontally scrollable preview table.

---

### `SCR-ADM-02` — Moderation Queue (`/admin/queue`)
- **Purpose:** Enable rapid, structured triage across all student submissions filtered by workflow status, course track, cohort type (`OPEN` vs. `CORPORATE`), and privacy risk level.
- **Layout:** `max-w-7xl` full-width SaaS worklist: Admin sub-nav; quick **Status Filter Tabs** (`Pending Review [default]`, `Approved (Ready)`, `Revision Requested`, `Published`, `Rejected / Unpublished`, `All`); multi-facet filter toolbar (`Course Category`, `Cohort Type`, `Privacy Risk Level`, `Sort Order`, keyword search); bordered white `ModerationDataTable` with pagination footer.
- **Components:** `StatusFilterTabs` with live badge counts, `QueueFilterToolbar`, `ModerationDataTable` (columns: `Project Title & Domain`, `Student & Cohort Pill [Open / Corporate B2B]`, `Course`, `Privacy Risk Badge`, `Quality Score (/100)`, `Consent Version`, `Status Badge`, `Submitted Age`, `Action`), `PaginationBar`.
- **Primary Actions:**
  - `"Inspect & Moderate"` button on `PENDING_REVIEW` rows (`→ SCR-ADM-03`).
  - `"Publish..."` / `"Inspect"` button on `APPROVED` rows (`→ SCR-ADM-03` / `SCR-ADM-05`).
- **Secondary Actions:**
  - Filter by `Cohort Type = CORPORATE` or `Privacy Risk = MEDIUM / HIGH`, sort by `Oldest Waiting First` or `Highest Quality Score`, `"Reset Filters"`, navigate to `SCR-ADM-01` or `SCR-ADM-06`.
- **Empty States:** Filtered empty view displays *"Không có bài gửi nào khớp bộ lọc hiện tại"* with `"Reset Queue Filters"` (`Secondary`) and `"Show All Submissions"` (`Ghost`).
- **Loading States:** Preserved table header with 6 skeleton rows while query parameters update.
- **Error States:** Inline retry banner inside table frame preserving active URL filter params.
- **Responsive Behavior:** Desktop (`≥ 1024px`): Full 9-column dense table. Tablet/Mobile (`< 1024px`): Filter controls wrap into 2 rows; secondary columns (`Consent Version`, `Submitted Age`) collapse into row subtitle metadata while keeping `Title`, `Privacy Risk`, `Status`, and `"Inspect"` visible.

---

### `SCR-ADM-03` — Submission Detail (Moderation Inspector) (`/admin/submissions/[id]`)
- **Purpose:** Give the moderator complete evidence in one screen—public formatted story preview, original raw student notes comparison, full-resolution sanitized screenshots, quality rubric breakdown, and cryptographic Student Consent Receipt—while enforcing read-only respect for student-consented prose (`BR-02`).
- **Layout:** `max-w-7xl` 12-column inspector workspace:
  - **Sticky Inspector Header:** Back link (`← Moderation Queue`), Submission Title, Status Badge, Cohort Type Badge (`CORPORATE B2B` highlighted in blue if enterprise), and quick Decision Bar triggers.
  - **Inspector View Tabs (`8 cols` main pane):** Tab 1 `Story & Visuals Preview` (active here) | Tab 2 `Privacy Findings & Mask Audit` (`SCR-ADM-04`) + inline toggle switch `"Compare Raw Student Notes Side-by-Side"`.
  - **Right Governance Sidebar (`4 cols`):** **Verified Student Consent Receipt Card**, **Quality Score Breakdown Card (`0–100`)**, **Moderation Decision Panel (`SCR-ADM-05`)**, and **Per-Submission Audit Timeline**.
- **Components:** `InspectorHeader`, `RawVsFinalComparisonToggle` (renders student's original 3 raw note blocks beside the final narrative to verify zero hallucination), `SanitizedScreenshotGallery` + `ScreenshotLightboxDialog` (click to zoom 100% and check visual redaction), `PublicAttributionPreviewCard`, `VerifiedConsentReceiptCard`, `SubmissionAuditTimeline`.
- **Primary Actions:**
  - Launch governed moderation decision (`Approve`, `Approve & Publish`, or `Publish` via embedded `SCR-ADM-05` panel).
- **Secondary Actions:**
  - Switch to `Privacy Findings` tab (`SCR-ADM-04`), toggle `"Compare Original Raw Notes"`, open screenshot in full-size Lightbox, open `Request Revision` or `Reject` modal (`SCR-ADM-05`), or click `"View Live Public Page"` (`→ SCR-PUB-02` when `PUBLISHED`).
- **Empty States:** If inspecting an unconsented `DRAFT` / `AI_GENERATED` record via `"All"` filter, Consent Receipt panel clearly displays muted warning: *"Học viên chưa ký xác nhận đồng ý đăng tải — Các nút Duyệt/Đăng bị khóa theo quy tắc hệ thống."*
- **Loading States:** Structured 8/4 split skeleton loader.
- **Error States:** `404` submission ID displays `"Không tìm thấy hồ sơ bài gửi"` with `"Back to Moderation Queue"` (`→ SCR-ADM-02`).
- **Responsive Behavior:** Desktop (`≥ 1024px`): `8/4` split with sticky right governance & decision sidebar. Tablet/Mobile (`< 1024px`): Tabs and content stack above Consent Receipt, followed by sticky bottom action bar opening Decision Dialogs.

---

### `SCR-ADM-04` — Privacy Findings Inspector (`/admin/submissions/[id]?tab=privacy`)
- **Purpose:** Allow moderators to audit every PII and corporate confidentiality finding detected by the Python scanner—verifying which critical spans were masked, inspecting any remaining `WARNING` flags, and validating corporate cohort anonymization before approving publication.
- **Layout:** Inside the `8-col` main pane of `/admin/submissions/[id]` (Tab 2: `Privacy Findings & Redaction Audit`), paired with the persistent `4-col` right Governance & Decision sidebar.
- **Components:** `PrivacyRiskBanner` (`LOW`, `MEDIUM`, or `HIGH` aggregate summary + corporate cohort policy reminder), `PrivacyFindingsAuditTable` (columns: `Rule Code`, `Severity Badge`, `Target Section`, `Detected Pattern Type / Masked Token`, `Resolution Status [MASKED / REMOVED / OPEN]`), `VisualScreenshotSafetyChecklist` (moderator visual verification helper listing attached screenshots with zoom button to confirm logos/tables are blurred), `"Re-Run Server Privacy Scan"` verification button.
- **Primary Actions:**
  - Confirm privacy readiness and trigger `"Approve"` (if clean) or `"Request Revision — Privacy Masking Needed"` (pre-selecting `VISUAL_REDACTION_NEEDED` / `TEXT_PRIVACY_CONCERN` in `SCR-ADM-05`).
- **Secondary Actions:**
  - `"Re-Run Deterministic Privacy Scan"` (`POST /submissions/{id}/privacy/scan` to re-verify zero open critical spans), `"Zoom Screenshot"` in Lightbox, switch back to `Story & Visuals Preview` (`SCR-ADM-03`).
- **Empty States:** When `0` findings were ever triggered on a 100% synthetic dataset submission, displays clean emerald audit card: *"0 cảnh báo PII hoặc dữ liệu doanh nghiệp trên toàn bộ văn bản."*
- **Loading States:** Table row skeletons during on-demand privacy re-scan.
- **Error States:** Re-scan failure toast with `"Retry Scan"`; highlighted red blocker banner if any `OPEN` `CRITICAL` finding exists (automatically disabling `"Approve"` and `"Publish"` buttons).
- **Responsive Behavior:** Findings audit table scrolls cleanly or collapses columns into stacked finding cards on `< 768px` while keeping `Severity`, `Rule Code`, `Resolution Status`, and decision triggers accessible.

---

### `SCR-ADM-05` — Approval / Rejection (& Revision / Publish) Interface
- **Purpose:** Provide mistake-proof, state-aware moderation controls that enforce mandatory structured reasons on revisions/rejections/takedowns and verify active student consent before approval or publication.
- **Layout:** Docked **Moderation Decision Card** inside the right sidebar of `/admin/submissions/[id]` (sticky bottom bar on mobile), launching focused `shadcn/ui` **Confirmation Dialogs (`max-w-lg`)** for state-changing decisions with feedback requirements.
- **Components:**
  - **Context-Aware Action Panel:**
    - When `PENDING_REVIEW`: `"Approve & Publish..."` (`Primary` blue), `"Approve Only"` (`Secondary`), `"Request Revision..."` (`Warning Outline` amber), `"Reject..."` (`Destructive` red outline).
    - When `APPROVED`: `"Publish to Public Showcase"` (`Primary` blue) + **`"Feature in Project Highlights"`** `<Switch>`, `"Return for Revision..."` (`Warning Outline`).
    - When `PUBLISHED`: `"Featured Highlight"` `<Switch>` (`PATCH /highlight`), `"Unpublish / Takedown..."` (`Destructive`).
    - When `UNPUBLISHED`: `"Restore to Approved"` (`Secondary`, enabled strictly when `consent.is_active == true`).
  - **Structured Decision Modals:**
    - *Request Revision Modal:* Required `Reason Category` `<Select>` (*Visual Screenshot Masking Needed*, *Clarify Business/Technical Insight*, *Corporate Naming Anonymization*, *Editorial Formatting*) + quick one-click constructive Vietnamese template chips + required `Feedback Note` `<Textarea>` (`≥ 10` chars).
    - *Reject Submission Modal:* Required `Rejection Category` `<Select>` + required `Explanation` `<Textarea>` + warning note that `REJECTED` is permanent.
    - *Publish Confirmation / Post-Decision Banner:* Post-action confirmation strip offering `"Review Next Pending Submission"` (`→ SCR-ADM-02`) or `"View Live Showcase Page"` (`→ SCR-PUB-02`).
- **Primary Actions:**
  - Confirm `Approve`, `Publish` (or atomic `Approve & Publish`), `Send Revision Request`, `Confirm Reject`, or `Confirm Takedown`.
- **Secondary Actions:**
  - Toggle `is_highlighted` (*Featured Highlight*), insert quick feedback template snippet in Revision Modal, `"Cancel"` dialog (`Esc`), `"Next Pending Item"` (`→ SCR-ADM-02`).
- **Empty States:** On terminal `REJECTED` items (or `UNPUBLISHED` items where student withdrew consent), action buttons are replaced by an informative read-only governance lock card explaining why no further publish action is permitted, alongside `"Back to Moderation Queue"`.
- **Loading States:** Modal confirm button displays spinner (`"Publishing & Issuing Badge..."`) and disables modal dismissal until transaction completes.
- **Error States:** Displays structured domain error inside modal (e.g., `409 STUDENT_CONSENT_REVOKED` or `422 Note must be at least 10 characters`) without losing typed moderator notes.
- **Responsive Behavior:** Desktop: Docked right-column card + centered `max-w-lg` modal. Mobile: Fixed bottom action bar launching full-width bottom sheet / dialog.

---

### `SCR-ADM-06` — Moderation History (`/admin/history`)
- **Purpose:** Provide an immutable, filterable platform-wide audit ledger proving who submitted, consented, reviewed, requested revisions, approved, published, or unpublished every project and when.
- **Layout:** `max-w-7xl` single-column workspace: Admin sub-nav (`Moderation History` active); filter bar (`Action Type` select, `Actor Role` [`ALL`, `ADMIN`, `STUDENT`], keyword/submission filter); bordered white chronological `AuditHistoryTable` with pagination.
- **Components:** `AuditFilterToolbar`, `AuditHistoryTable` (columns: `Timestamp`, `Submission Title` [link to `SCR-ADM-03`], `Actor Name & Role Pill`, `Action Badge`, `Transition [From -> To]`, `Reason Category & Note`).
- **Primary Actions:**
  - Click any audited submission title or `"Inspect Submission"` link (`→ SCR-ADM-03`).
- **Secondary Actions:**
  - Filter by `Action` (`PUBLISH`, `REQUEST_REVISION`, `REJECT`, `UNPUBLISH`, `SUBMIT_CONSENT`), `"Reset Filters"`, navigate to `SCR-ADM-01` or `SCR-ADM-02`.
- **Empty States:** Filtered empty state (*"Không tìm thấy bản ghi kiểm duyệt phù hợp"*) with `"Reset Audit Filters"` button.
- **Loading States:** 8-row audit table skeleton.
- **Error States:** Inline error state with `"Retry"` button.
- **Responsive Behavior:** Desktop: Full 6-column audit log table. Mobile: Chronological vertical timeline cards displaying timestamp, action badge, `From → To` pills, actor, note, and `"Inspect"` link.

---

## 4. Module D — Public Showcase Screens (*"Góc sản phẩm học viên"*)

### `SCR-PUB-01` — Gallery Landing Page (`/`)
- **Purpose:** Inspire prospective learners, alumni peers, and corporate HR/L&D visitors with credible, privacy-safe real student projects across Power BI, Microsoft Fabric, AI & Copilot, and Data Analytics—while motivating current students to share their own work.
- **Layout:** Clean white/light B2B showcase layout (`max-w-7xl`):
  1. **Compact Editorial Hero Strip (`bg-white border-b border-slate-200`):** Crisp Vietnamese headline (*"Góc sản phẩm học viên Datapot"*), 1-sentence value subtitle (*"Khám phá các báo cáo Power BI, kiến trúc Microsoft Fabric và ứng dụng AI & Copilot thực chiến từ học viên Datapot"*), subtle trust metrics pills (*Verified Capstone Projects · Privacy-Safe Showcases*), and `"Chia sẻ dự án của bạn"` CTA button.
  2. **Project Highlights Spotlight Section (`"Sản phẩm học viên tiêu biểu"`):** 3-column featured card grid with subtle purple `Featured` accent border (`border-violet-200 bg-violet-50/30`).
  3. **Course Categories & Integrated Search/Filter Bar (`SCR-PUB-03` anchor)** followed by the **3-Column Published Project Gallery Grid** and pagination.
- **Components:** `ShowcaseHeroBanner`, `FeaturedHighlightsGrid` (3 featured `ProjectCard` items), `CourseCategoryTabStrip` (`All`, `Power BI`, `Microsoft Fabric`, `AI & Copilot`, `Data Analytics` with live `PUBLISHED` counts), `PublishedProjectGrid` (3-column `ProjectCard` grid showing sanitized `16:10` thumbnail, course pill, domain label, title, 2-line summary, tool chips, attribution-safe author name, and Digital Badge icon).
- **Primary Actions:**
  - Click any `ProjectCard` (Highlight or Gallery) to open `SCR-PUB-02` (`/showcase/[slug]`).
  - `"Chia sẻ dự án của bạn"` (*Submit Your Project*) CTA (`Primary` blue button → routes to `SCR-STU-02` if active persona is `STUDENT`, or opens a 1-click prompt switching Demo Persona to `Student` and opening `/student/new`).
- **Secondary Actions:**
  - Switch Course Category tabs, engage keyword search or filters (`→ SCR-PUB-03`), paginate gallery results.
- **Empty States:** If `0` projects are `PUBLISHED` in the entire database, displays a clean white showcase card (*"Thư viện dự án đang được cập nhật"*) with `"Be the First Student to Share a Project"` CTA (`→ SCR-STU-02`).
- **Loading States:** 3 highlight card skeletons + 6 gallery card skeletons (`16:10` thumbnail box + 3 text shimmer lines).
- **Error States:** Clean non-technical fallback card (*"Không thể kết nối máy chủ thư viện dự án"*) with `"Thử tải lại (Retry)"` button.
- **Responsive Behavior:** Desktop (`≥ 1024px`): 3-column project card grid. Tablet (`640–1023px`): 2-column card grid; horizontally scrollable Course Category tabs. Mobile (`< 640px`): 1-column full-width cards with generous touch targets (`≥ 44px`).

---

### `SCR-PUB-02` — Project Detail Page (`/showcase/[slug]`)
- **Purpose:** Present a published student project as an authoritative, shareable professional portfolio case study—showcasing sanitized visuals, structured technical narrative, and verified Datapot Digital Badge while respecting corporate anonymization preferences.
- **Layout:** `max-w-6xl` portfolio layout:
  - **Top Breadcrumb & Share Bar:** `← Quay lại Góc sản phẩm học viên` (`SCR-PUB-01`) + quick share buttons.
  - **Project Header:** Course Category pill, Industry Domain pill, `Featured Highlight` purple badge (if highlighted), bold `Display` title, published date, and clickable `Tools & Techniques` chips.
  - **Main Content Grid (`12 cols`):**
    - **Left Column (`8 cols`):** **Sanitized Screenshot Carousel & Lightbox Viewer** (`16:10` high-clarity container with thumbnail strip and click-to-zoom modal) followed by the **4-Section Structured Case Study** (*Tóm tắt dự án / Executive Summary*, *Bài toán thực tế / Business Challenge*, *Giải pháp & Kiến trúc kỹ thuật / Technical Solution*, *Phát hiện chính & Giá trị mang lại / Key Insights*).
    - **Right Sticky Sidebar (`4 cols`):** **Author & Verified Digital Badge Card** (displaying author name, role/anonymized cohort subtitle per `ANONYMIZED_ORG` vs. `FULL_PROFILE`, and Datapot Showcase Badge), **Share & Social Post Copy Card** (expandable preview of ready-to-share social caption + copy buttons), and **Course Track Info Card**.
  - **Bottom Discovery Section:** *"Dự án cùng khóa học"* (up to 3 related `PUBLISHED` `ProjectCard` items so visitors continue exploring without hitting a dead end).
- **Components:** `BreadcrumbBar`, `SanitizedImageCarousel` + `ScreenshotLightboxDialog`, `CaseStudySectionCards`, `AuthorAndDigitalBadgeCard`, `SocialShareCopyCard` (with `"Copied!"` emerald checkmark feedback), `RelatedProjectsRow`.
- **Primary Actions:**
  - `"Copy Project Link"` (`Primary` blue button with instant clipboard copy + confirmation toast).
  - `"Copy Ready-to-Share Social Post"` (`Secondary` button copying pre-formatted LinkedIn/Facebook caption).
- **Secondary Actions:**
  - Open screenshots in full-screen Lightbox, click Course Category pill or Tool chip (`→ SCR-PUB-03` filtered gallery), click a Related Project card (`→ SCR-PUB-02`), `"Back to Gallery"` (`→ SCR-PUB-01`), or `"Submit Your Own Project"` (`→ SCR-STU-02`).
- **Empty States:** If `0` related projects exist in the same course category, the bottom section gracefully switches to *"Khám phá tất cả dự án học viên"* button routing to `SCR-PUB-01`.
- **Loading States:** Hero title skeleton + `16:10` image frame skeleton + 4 prose block skeletons + right sidebar badge card skeleton.
- **Error States:** Requesting any non-existent, `DRAFT`, `PENDING_REVIEW`, `REJECTED`, or `UNPUBLISHED` slug (`404`) renders a clean, branded **"Project Not Available"** card (*"Dự án này không tồn tại hoặc hiện không được công khai trên Góc sản phẩm học viên"*) with `"Explore Published Projects"` primary button (`→ SCR-PUB-01`).
- **Responsive Behavior:** Desktop (`≥ 1024px`): `8/4` case study + sticky author/share sidebar; 3-column related projects. Tablet/Mobile (`< 1024px`): Single-column reading flow placing Title → Screenshot Carousel → Author & Badge Card → 4 Case-Study Sections → Share Card → stacked Related Projects.

---

### `SCR-PUB-03` — Search and Filter Interface (`/?q=...&course=...&domain=...&tag=...&featured=...`)
- **Purpose:** Allow visitors (prospective B2C students researching specific skills like `DAX` or `Lakehouse`, and corporate HR/L&D buyers researching industry domains like `Finance` or `Retail`) to narrow published showcases instantaneously with URL-shareable filter state.
- **Layout:** Integrated sticky discovery toolbar (`bg-white/95 border-y border-slate-200 py-3`) positioned directly above the Published Project Gallery grid on `/`, synchronizing every filter state with URL query parameters (`?q=&course=&domain=&tag=&featured=&sort=`).
- **Components:** `CourseCategoryTabStrip` (`All`, `Power BI`, `Microsoft Fabric`, `AI & Copilot`, `Data Analytics`), `DebouncedKeywordSearchInput` (`200ms` debounce with clear `×` button), `IndustryDomainSelect`, `ToolTagSelect`, `HighlightsOnlySwitch` (*"Chỉ hiện sản phẩm tiêu biểu"*), `SortOrderSelect` (`Featured First`, `Newest Published`), `ActiveFilterChipsRow` (removable filter pills + live counter *"Hiển thị 4 dự án phù hợp"* + `"Clear All Filters"` link).
- **Primary Actions:**
  - Select matching `ProjectCard` from filtered results (`→ SCR-PUB-02`).
- **Secondary Actions:**
  - Combine or remove individual filter chips, toggle `"Highlights Only"`, change sort order, or click `"Clear All Filters"` (`→ SCR-PUB-01` unfiltered gallery).
- **Empty States:** Zero-match query renders a friendly bordered empty-state panel: *"Không tìm thấy dự án đã xuất bản nào khớp với từ khóa / bộ lọc hiện tại"* accompanied by a prominent `"Clear All Filters"` (`Primary` blue button) and quick-pick Course Category pills (*Power BI*, *Microsoft Fabric*, *AI & Copilot*).
- **Loading States:** Subtle inline spinner inside search input + `opacity-60` transition on existing card grid (`< 300 ms` local Postgres query) avoiding jarring full-page flashes during typing.
- **Error States:** Filter fetch error displays inline alert above grid with `"Retry Search"` and `"Reset Filters"`.
- **Responsive Behavior:** Desktop (`≥ 1024px`): Single clean horizontal toolbar row + Category tabs above. Tablet/Mobile (`< 1024px`): Search input + scrollable Category pills remain pinned on top, while secondary facets (`Industry Domain`, `Tool Tag`, `Highlights Only`, `Sort`) tuck into a clean `"Filters (N active)"` button opening a mobile bottom `Sheet` with `"Apply Filters"` and `"Reset"`.
