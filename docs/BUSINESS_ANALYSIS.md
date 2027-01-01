# Business Discovery & Requirement Analysis — Datapot Showcase

- **Document ID:** `BA-DATAPOT-SHOWCASE-01`
- **Role:** Senior Product Analyst & Frontier AI Deployment Engineer
- **Source Assessment:** `assessment/Bài khảo sát - Frontier AI Deployment Engineer.pdf` (Datapot Analytics · Product Development Department)
- **Delivery Mode:** Technical Assessment Prototype (100% Synthetic Data · Simulated Local AI Pipeline · No Real External AI APIs · No External Integrations)

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Business Problem](#2-business-problem)
3. [Stakeholder Analysis](#3-stakeholder-analysis)
4. [Pain Point Analysis](#4-pain-point-analysis)
5. [Business Objectives](#5-business-objectives)
6. [Functional Requirements](#6-functional-requirements)
7. [Non-Functional Requirements](#7-non-functional-requirements)
8. [Assumptions](#8-assumptions)
9. [Scope and Exclusions](#9-scope-and-exclusions)
10. [Key Success Metrics](#10-key-success-metrics)
11. [Business Risks & Mitigation Matrix](#11-business-risks--mitigation-matrix)

---

## 1. Executive Summary

Datapot Analytics delivers practical training programs in **Power BI, Microsoft Fabric, Data Analytics, AI, and Copilot** across both **open public cohorts (`lớp mở`, B2C)** and **enterprise training programs (`lớp doanh nghiệp`, B2B)**. Throughout these programs, learners produce high-value analytical reports, data pipelines, dashboards, and applied AI solutions. However, the vast majority of these learning artifacts remain invisible outside the classroom.

### Core Diagnosis
Based on the assessment brief, value leakage occurs on two sides:
1. **Supply-Side Friction (Students):** Learners rarely publish their projects externally because they **(a)** lack a dedicated, official showcase destination (*"không biết đăng ở đâu"*), **(b)** experience high writing friction translating technical charts into compelling stories (*"ngại viết"*), **(c)** fear exposing confidential corporate or personal data embedded in dashboards (*"sợ lộ dữ liệu công ty"*), and **(d)** perceive insufficient personal or career return on effort (*"không thấy lợi ích"*).
2. **Operations-Side Bottleneck (Datapot):** Collecting student artifacts, rewriting rough notes into engaging case studies, checking screenshots/text for sensitive data, and chasing explicit publishing permission are handled **entirely manually** (*"thu thập, biên tập và xin phép đăng tải vẫn làm thủ công, tốn nhiều công sức"*), limiting publishing throughput to a tiny fraction of graduates.

### Proposed Solution — *Datapot Showcase*
**Datapot Showcase** is a self-contained, human-in-the-loop web platform that unites the three pillars outlined in the assessment into a single governed workflow:
1. **Low-Friction Intake + Simulated AI Editorial & Privacy Engine:** Students submit 3–5 rough bullet points and project screenshots in under 4 minutes. A deterministic local AI simulation pipeline automatically drafts a structured case study + social sharing caption while scanning text and flagging/masking confidential corporate metrics and Personal Identifiable Information (PII), paired with an interactive screenshot redaction/blur tool.
2. **Dual-Gate Governance (Student Consent → Internal Moderation):** Before anything reaches internal reviewers, the student reviews the AI-drafted story and sanitized visuals side-by-side, edits freely, and records **explicit, auditable publishing consent**. Teaching Assistants (TAs), Instructors, or Marketing moderators then verify technical quality and data safety before publication.
3. **Public Showcase Hub (*"Góc sản phẩm học viên"*) & Quality-Gated Recognition:** Approved projects appear in a searchable public portfolio library with course filters, Hall of Fame endorsements, verifiable digital showcase badges, and milestone points—rewarding **approved quality** rather than raw submission spam.

> [!IMPORTANT]
> **Prototype Engineering Constraints:** In strict accordance with technical assessment rules, this prototype uses **100% synthetic data**, runs a **deterministic/rule-driven local AI simulation engine** (no real external LLM/Vision API calls), and operates as a **standalone application with zero external third-party integrations**.

---

## 2. Business Problem

### 2.1 Operational Context at Datapot
Datapot trains data and AI practitioners across two distinct learner segments:
- **Open Enrollment Learners (`Lớp mở` — B2C):** Working analysts, domain specialists (Finance, Supply Chain, HR, Marketing), university students, and career switchers seeking practical portfolio proof and career advancement.
- **Corporate Training Cohorts (`Lớp doanh nghiệp` — B2B):** Teams sponsored by client organizations' HR / Learning & Development (L&D) departments, who frequently build capstone reports and Copilot/AI workflows directly around internal business challenges.

Despite strong instructional outcomes across Power BI, Microsoft Fabric, AI, and Copilot courses, Datapot faces a **"Silent Value Gap"**: great student projects happen inside courses, yet almost none become visible public assets.

### 2.2 Why Students Do Not Share Their Learning Projects
Analyzing the four behavioral barriers identified in the assessment reveals structural friction across motivation, capability, and psychological safety:

1. **Channel Ambiguity (*"Không biết đăng ở đâu"*):**
   - There is no central, authoritative Datapot portfolio hub where technical learning projects naturally belong.
   - Posting raw Power BI screenshots or Fabric architecture notes on personal Facebook/LinkedIn feeds without official framing feels out of place or boastful to many technical learners, while class chat groups disappear once a cohort ends.
2. **Authoring Friction & Cognitive Load (*"Ngại viết"*):**
   - Data and BI learners are trained to build DAX measures, star schemas, lakehouses, and prompt pipelines—not marketing narratives.
   - Writing a clear, structured project story (Business Context → Technical Solution → Insights) from scratch requires 60–120 minutes of extra effort after finishing a demanding capstone, triggering writer's block and procrastination.
3. **Data Confidentiality & Compliance Anxiety (*"Sợ lộ dữ liệu công ty"*):**
   - The most impactful Power BI dashboards and AI workflows often model real workplace problems—carrying company names, internal KPIs, VND/USD revenue numbers, customer/supplier records, or proprietary schemas.
   - Even when learners want to share their technical achievement, uncertainty over *what constitutes a leak* and *how to sanitize numbers/screenshots safely* leads them to default to complete silence rather than risk violating employer NDAs or data privacy policies.
4. **Perceived Value Deficit (*"Không thấy lợi ích"*):**
   - Without a shareable, Datapot-verified portfolio URL, digital credential/badge for LinkedIn/CVs, instructor endorsement, or continuing-education incentives, the student bears 100% of the effort and risk while capturing almost zero immediate career or learning reward.

### 2.3 Why Datapot Struggles with Collecting and Publishing Projects
On Datapot's side, turning raw student work into publishable stories currently breaks down across four manual handoffs:

```mermaid
flowchart LR
    A["Scattered Artifacts (Chat, Folders, Local Files)"] -->|"Manual scouting by TA/Instructor"| B["Ad-hoc Outreach to Student"]
    B -->|"Slow chat back-and-forth"| C["Manual Copywriting by Marketing"]
    C -->|"Manual screenshot & PII check"| D["Re-chasing Student / B2B Consent"]
    D -->|"High drop-off & multi-week delay"| E["Rare Published Post"]
```

1. **Fragmented Collection:** Capstone projects sit across disparate drives, presentation decks, or local `.pbix` files with no standardized metadata (business problem, tools used, cohort type, sensitivity status).
2. **Context Loss Between Teaching & Marketing:** Instructors and TAs understand *why* a student's DAX model or Fabric pipeline is technically impressive, whereas Marketing owns storytelling and publishing channels. Bridging this gap manually requires repeated interviews and rewrites.
3. **Labor-Intensive Sanitization:** Manually inspecting dense dashboard visuals and narrative paragraphs for company logos, employee names, emails, or financial figures is tedious and error-prone.
4. **Unstructured Consent Tracking:** Obtaining explicit permission from students—and re-confirming permission *after* Marketing edits their story, or checking corporate restrictions for B2B cohorts—happens via informal chat messages with no centralized audit trail.

### 2.4 Desired Business Outcomes
Datapot aims to transform student project sharing from a sporadic, high-labor campaign activity into a **continuous, safe, low-friction flywheel** that achieves:
- **Authentic Social Proof & Organic Acquisition:** Build a rich, credible public library (*"Góc sản phẩm học viên"*) demonstrating tangible outcomes across Power BI, Microsoft Fabric, AI, and Copilot to boost B2C course conversion and B2B enterprise training trust.
- **Drastic Reduction in Editorial & Operational Overhead:** Automate first-draft storytelling, sensitive-data detection, and consent collection so internal teams spend minutes reviewing rather than hours chasing and writing.
- **Zero-Incident Data Safety & Trust:** Protect corporate client confidentiality and personal privacy by embedding redaction guardrails and explicit student confirmation directly into the publishing pipeline.
- **Higher Learner Pride, Retention & Advocacy:** Give graduates verifiable career assets (portfolio showcase pages, digital badges, instructor endorsements) and structured incentives for continued learning across Datapot's course ecosystem.

---

## 3. Stakeholder Analysis

The platform serves six interconnected stakeholder groups identified from the assessment brief and operational governance needs.

### 3.1 Detailed Stakeholder Profiles

#### 1. Students (`Học viên` — Open/B2C & Corporate/B2B)
- **Needs:**
  - Effortless way (≤ 4 minutes) to turn rough technical notes and screenshots into a polished, professional showcase story without having to be a strong copywriter.
  - Confidence that company names, confidential numbers, and personal identifiers are detected and masked before anyone outside sees the post.
  - Full editorial control and final sign-off over how their work and identity are represented (including the option to anonymize workplace context).
  - Tangible recognition: verifiable portfolio link for CV/LinkedIn, official Datapot digital badge, instructor recognition, and course reward points.
- **Responsibilities:**
  - Provide truthful project context and upload static visuals (never raw confidential source datasets).
  - Declare cohort/data sensitivity status accurately (e.g., synthetic dataset vs. anonymized workplace case).
  - Review the AI-generated narrative and visual redactions carefully, adjust any inaccuracies, and grant explicit publishing consent.

#### 2. Instructors (`Giảng viên`)
- **Needs:**
  - Fast mechanism during capstone reviews to nominate standout student work without writing promotional posts themselves.
  - Visibility into real learner outcomes across cohorts to refine curriculum examples and highlight teaching impact.
- **Responsibilities:**
  - Encourage showcase participation at course milestones (capstone presentation / graduation).
  - Optionally endorse standout projects (*"Instructor Pick" / Hall of Fame*) and flag subtle domain/technical inaccuracies if escalated by TAs or Marketing.

#### 3. Teaching Assistants (`Trợ giảng`)
- **Needs:**
  - Clear, structured checklist to verify that a submitted project genuinely belongs to the student and meets baseline technical validity without lengthy back-and-forth messaging.
  - Quick revision-request templates when a dashboard screenshot is unreadable or still contains visible internal labels.
- **Responsibilities:**
  - Act as first-line technical and completeness reviewers during cohort wrap-up.
  - Verify project authenticity against cohort rosters/capstones and validate technical tags (e.g., Power BI DAX, Fabric Lakehouse, Copilot Studio).

#### 4. Marketing Team (`Bộ phận Marketing`)
- **Needs:**
  - Steady, searchable pipeline of pre-consented, pre-sanitized, well-structured student case studies and social snippets segmented by course track and industry domain.
  - Assurance that every queued project already carries explicit student consent and passed automated privacy checks before publication.
  - Ability to feature top stories on the *"Góc sản phẩm học viên"* showcase hub and copy ready-to-post social summaries.
- **Responsibilities:**
  - Review editorial tone, brand alignment, and final visual presentation prior to public release.
  - Curate featured collections / course Hall of Fame spotlights and monitor showcase engagement metrics.

#### 5. Corporate HR / L&D Representatives (`Nhân sự – Đào tạo của doanh nghiệp khách hàng`)
- **Needs:**
  - Clear visibility into tangible post-training skill application by sponsored employees (proof of training ROI for leadership).
  - Ironclad assurance that **zero proprietary corporate data, internal metrics, client names, or internal system schemas** from B2B cohorts are ever published publicly without authorization.
  - Option for B2B employee projects to remain restricted/anonymized or showcased strictly as sanitized capability summaries.
- **Responsibilities:**
  - Define corporate cohort sharing policy upfront (e.g., *Synthetic Data Only for Public Showcase* vs. *Anonymized Case Summary* vs. *Internal-Only Recognition*).
  - Review cohort impact summaries and report any brand/confidentiality concerns for immediate takedown if needed.

#### 6. Platform Administrators (`Quản trị viên nền tảng / Bộ phận Vận hành & Phát triển Sản phẩm`)
- **Needs:**
  - Centralized control over moderation queues, consent audit logs, privacy redaction rules, course taxonomies, and badge/reward thresholds.
  - Immediate emergency unpublish/takedown capability and transparent audit history for compliance governance.
- **Responsibilities:**
  - Configure system policies, course catalogs, sensitivity rule dictionaries, and incentive rules.
  - Oversee role permissions, audit trails, moderation SLAs, and post-publication takedown requests.

### 3.2 End-to-End Stakeholder Interaction Flow

```mermaid
sequenceDiagram
    actor S as Student
    participant AI as Simulated AI & Privacy Engine
    actor TA as TA / Instructor
    actor M as Marketing / Admin
    actor P as Public & Corporate Viewers

    S->>AI: 1. Submit rough bullets, screenshots & cohort mode
    AI-->>S: 2. Return structured story, social draft & PII/confidential redaction warnings
    S->>S: 3. Edit draft, apply/verify screenshot blur masks & check explicit consent
    S->>TA: 4. Submit confirmed package to Moderation Queue
    TA->>M: 5. Verify authenticity, technical tags & privacy safety (or request revision)
    M->>P: 6. Approve & publish to "Góc sản phẩm học viên" + issue Digital Badge
```

---

## 4. Pain Point Analysis

The table below maps each stakeholder's current operational problem to its underlying root cause, the targeted product solution in **Datapot Showcase**, and the expected measurable value.

| Stakeholder | Current Problem | Root Cause | Proposed Solution | Expected Value |
| :--- | :--- | :--- | :--- | :--- |
| **Students (`Học viên` — Authoring & Channel)** | Rarely share completed Power BI, Fabric, or AI projects despite strong technical work (*"không biết đăng ở đâu, ngại viết"*). | No official portfolio destination on Datapot; high cognitive effort required to write a compelling narrative from technical charts. | Guided 3-minute submission form paired with a **Simulated AI Case-Study Writer** that converts brief bullet points into a structured story + social caption, published directly to *"Góc sản phẩm học viên"*. | Cuts student authoring time from ~90 mins to < 5 mins; gives learners an official, shareable portfolio URL. |
| **Students (`Học viên` — Data Privacy Fear)** | Self-censor and withhold impactful projects due to fear of exposing workplace numbers, client names, or PII (*"sợ lộ dữ liệu công ty"*). | Learners apply skills to real work problems but lack automated tools or clear guidance to detect and sanitize sensitive text and dashboard visuals. | **Automated Text PII/Confidential Scanner** (flagging/masking company names, currency figures, emails, phones, IDs) + **Interactive Screenshot Blur/Redaction Studio** + mandatory pre-submission **Student Preview & Consent Gate**. | Eliminates ambiguity around safe sharing; keeps students in 100% control of final text and masked screenshots before submission. |
| **Students (`Học viên` — Motivation Deficit)** | Perceive little personal career or learning benefit from spending time documenting projects (*"không thấy lợi ích"*). | No verifiable credential, public attribution, or structured reward connected to sharing high-quality capstone outcomes. | **Quality-Gated Recognition Engine**: automatic verifiable Digital Badge, Showcase Reward Points (redeemable toward future course milestones), cohort Hall of Fame spotlight, and LinkedIn-ready share card upon approval. | Converts project sharing into tangible career capital (CV/LinkedIn proof) and ongoing learning incentives. |
| **Instructors (`Giảng viên`)** | Exceptional capstone projects fade away after final class presentations without becoming lasting exemplars. | No lightweight mechanism during grading/demo day to nominate projects or add authoritative technical endorsement without writing long posts. | **Instructor Endorsement / Nomination Tag** (*"Instructor Pick"*) inside the moderation workspace and course-based Hall of Fame filtering. | Showcases teaching excellence, inspires incoming cohorts with real benchmarks, and requires < 1 minute of instructor effort. |
| **Teaching Assistants (`Trợ giảng`)** | Spend repetitive manual effort chasing students via chat for project files, descriptions, and basic formatting fixes. | Unstructured intake via chat/folders lacks validation rules, required metadata fields, or standardized revision feedback loops. | **Standardized Intake Schema & Triage Queue** with automated completeness checks, AI privacy risk badges (`Low/Medium/High`), and one-click revision feedback templates. | Reduces TA follow-up overhead by >75% while ensuring consistent technical categorization across cohorts. |
| **Marketing Team (`Bộ phận Marketing`)** | Chronic shortage of authentic student success stories; publishing even a few projects takes hours of manual interviewing, rewriting, and permission chasing. | Technical-to-story translation, image masking, and consent collection are completely decoupled and executed manually one student at a time. | **Pre-Consented Moderation & Publishing Pipeline** delivering AI-structured case studies, pre-generated social copy, verified consent records, and instant publishing to the public Showcase Gallery. | Cuts internal production effort from 2–3 hours to ~5–10 minutes per showcase and scales monthly UGC volume 5x–8x. |
| **Corporate HR / L&D (`Nhân sự – Đào tạo DN`)** | Worry that employees sharing course projects might leak proprietary enterprise KPIs, while simultaneously struggling to visualize concrete post-training outcomes. | Open social sharing lacks enterprise confidentiality guardrails, cohort-level visibility controls, and structured anonymization rules. | **Corporate Cohort Governance Mode**: enforces anonymized/synthetic-data verification flags on B2B submissions, blocks unredacted corporate identifiers, and provides a sanitized **Cohort Outcome Showcase View**. | Protects enterprise client confidentiality (zero data leaks) while giving HR/L&D clear visual evidence of training ROI. |
| **Platform Administrators (`Quản trị viên hệ thống`)** | Lack centralized visibility into who consented to what, whether sensitive data was checked, and how to prevent low-quality incentive gaming. | Informal chat permissions leave no audit trail, and naive submission rewards risk encouraging low-effort spam. | **Immutable Consent & Moderation Audit Log**, configurable sensitivity dictionaries, **approval-gated reward issuance**, and instant one-click **Unpublish / Takedown** control. | Ensures legal/privacy compliance traceability, sustainable reward economics, and controlled moderation workload. |

---

## 5. Business Objectives

To align product engineering directly with Datapot's commercial and educational strategy, the project targets four measurable business objectives:

| ID | Objective Pillar | Strategic Goal | Target Outcome (MVP Benchmark) |
| :--- | :--- | :--- | :--- |
| **BO-01** | **Student Showcase Activation** | Overcome writing friction, channel ambiguity, and value deficit so graduates actively share learning outcomes. | Achieve **25%–35% voluntary project submission rate** among graduating students across Power BI, Fabric, AI & Copilot cohorts. |
| **BO-02** | **Operational Efficiency via AI Automation** | Replace manual collection, first-draft copywriting, basic redaction checks, and chat-based permission chasing with a structured pipeline. | Reduce internal staff effort per published student project by **≥ 85%** (from ~120–180 minutes manual work down to **≤ 10 minutes** moderation review). |
| **BO-03** | **Zero-Leak Data Privacy & Governance** | Guarantee corporate confidentiality, personal data safety, and verifiable student consent across every published artifact. | Maintain **0 unauthorized PII or corporate data leakage incidents** and **100% explicit, timestamped student consent coverage** prior to publication. |
| **BO-04** | **Credible Brand Social Proof & Engagement** | Build an evergreen, searchable library (*"Góc sản phẩm học viên"*) that demonstrates real Datapot learning impact to prospective B2C learners and B2B L&D buyers. | Grow approved public showcases from < 5/month (manual baseline) to **30–50 approved high-quality showcases/month** with **≥ 50%** author social sharing rate. |

---

## 6. Functional Requirements

> [!NOTE]
> All AI capabilities specified below are engineered for this prototype as **deterministic, inspectable local simulation services** (template composition, heuristic/regex entity analysis, and client/server canvas redaction) using **synthetic data only**, with **no external AI APIs** and **no external third-party integrations**.

### 6.1 Module A — Guided Low-Friction Project Submission
- **FR-01 (`Core MVP`) — Structured Quick-Submit Form:** Allow a student to initiate a project showcase by selecting Course Track (*Power BI, Microsoft Fabric, AI & Copilot, SQL / Data Analytics*), Cohort Type (*Open Class `Lớp mở`* vs. *Corporate Class `Lớp doanh nghiệp`*), Industry Domain (e.g., Retail, Finance, Supply Chain, HR, Operations), Tools Used tags, and 3–5 short guided bullet prompts (*Problem / Goal*, *Approach / Techniques*, *Key Result / Learning*).
- **FR-02 (`Core MVP`) — Visual Artifact Upload & Sample Picker:** Allow students to upload static project screenshots (`PNG`/`JPG`/`WEBP`) or select from pre-seeded synthetic dashboard screenshots for rapid assessment demo testing, while explicitly disallowing raw data files (`.xlsx`, `.csv`, `.pbix`, `.parquet`).
- **FR-03 (`Core MVP`) — Data Source & Attribution Preference:** Require the student to declare the underlying data source category (*100% Synthetic / Public Dataset*, *Anonymized / Scaled Workplace Structure*, or *Corporate Capstone*) and choose public display attribution (*Full Name & Role* vs. *First Name / Anonymized Company*).

### 6.2 Module B — Simulated AI Editorial & Privacy Guardrail Pipeline
- **FR-04 (`Core MVP`) — Automated Case-Study Narrative Generation:** Transform brief, informal Vietnamese/English bullet notes into a polished, well-structured showcase article containing: (1) Engaging Title, (2) Executive Summary, (3) Business Challenge, (4) Technical Architecture & Tools Applied, and (5) Actionable Insights & Learning Reflection—strictly grounded in user-provided facts without fabricating unstated numerical metrics.
- **FR-05 (`Core MVP`) — Ready-to-Share Social Copy Generation:** Automatically generate a concise, first-person social sharing caption (optimized for LinkedIn / Facebook with relevant hashtags such as `#Datapot`, `#PowerBI`, `#MicrosoftFabric`, `#AICopilot`) so graduates can share externally in one click once published.
- **FR-06 (`Core MVP`) — Automated Text PII & Confidential Entity Scanner:** Scan student raw inputs and generated drafts using deterministic rule sets and pattern matchers to detect and highlight high-risk tokens:
  - Personal Information: email addresses, Vietnamese/international phone numbers, citizen/employee IDs, full person-name lists in sensitive contexts.
  - Corporate Confidentiality Indicators: explicit corporate legal suffixes (`Công ty TNHH`, `JSC`, `Corp`, seeded enterprise client names), exact sensitive currency/revenue figures (`VNĐ`, `tỷ đồng`, `USD`, profit margin percentages), internal database connection strings/URLs, and confidential keywords.
- **FR-07 (`Core MVP`) — Automated Redaction Suggestions & Privacy Risk Score:** Automatically produce a suggested sanitized text version (e.g., replacing `"Công ty ABC đạt doanh thu 142.5 tỷ VNĐ"` with `"[Doanh nghiệp bán lẻ] tối ưu báo cáo doanh thu [Đã ẩn số liệu thực tế]"`) alongside an explainable **Privacy Risk Score (`Low`, `Medium`, `High`)** listing every detected flag.
- **FR-08 (`Core MVP`) — Visual Screenshot Redaction / Blur Tool:** Provide simulated sensitive-zone detection warnings on uploaded dashboard screenshots paired with an interactive browser-based **Blur / Masking Box Editor**, allowing the student (and moderator if needed) to draw opaque/blurred redaction rectangles over logos, KPI cards, or table columns and save the flattened sanitized image.

### 6.3 Module C — Student Preview, Editing & Explicit Consent Gate
- **FR-09 (`Core MVP`) — Side-by-Side AI Draft Review & Inline Editor:** Present the student with a transparent comparison between their original notes and the AI-polished draft + redacted screenshots, enabling full inline editing of every section before submission to moderation.
- **FR-10 (`Core MVP`) — Mandatory Explicit Consent & IP Attestation:** Block progression to moderation until the student actively checks explicit confirmation statements attesting that:
  1. They are the creator of the submitted project work and retain intellectual property ownership while granting Datapot a non-exclusive, revocable license to display and promote the showcase.
  2. All confidential employer data and third-party personal data have been removed, anonymized, or replaced with synthetic figures.
  3. They approve the exact previewed text and visuals for publication under their chosen attribution mode.
- **FR-11 (`Core MVP`) — Self-Service Withdrawal / Unpublish Request:** Allow a student to view the live status of their submissions (`Draft`, `Pending Review`, `Revision Requested`, `Published`, `Rejected`, `Unpublished`) and trigger an immediate unpublish/withdrawal request if their employment or privacy circumstances change.

### 6.4 Module D — Internal Moderation & Governance Workspace
- **FR-12 (`Core MVP`) — Moderation Queue & Risk Triage Dashboard:** Provide internal reviewers (TA, Instructor, Marketing, Admin) with a filterable review queue displaying submission status, course track, cohort type (`Open` vs. `Corporate`), AI Privacy Risk Score, unresolved redaction warnings, and consent timestamp.
- **FR-13 (`Core MVP`) — Review Actions & Feedback Loop:** Allow authorized reviewers to inspect the full submission package, record technical verification, toggle *"Featured / Instructor Pick"* status, and execute governed state transitions: **Approve & Publish**, **Request Revision** (sending structured feedback back to the student), **Reject** (with reason), or **Unpublish / Takedown** an already live project.
- **FR-14 (`Nice-to-Have`) — Corporate Cohort Safety Policy Enforcement:** Automatically flag submissions tagged as `Corporate Class (B2B)` as minimum `Medium` privacy scrutiny, enforcing anonymized employer naming by default and offering a sanitized *Corporate Cohort Impact Summary* view for B2B L&D stakeholders.

### 6.5 Module E — Public Showcase Portal (*"Góc sản phẩm học viên"*)
- **FR-15 (`Core MVP`) — Searchable & Filterable Showcase Gallery:** Render a responsive public showcase hub featuring approved projects with search by keyword and multi-facet filtering by Course Track (*Power BI, Microsoft Fabric, AI & Copilot*), Industry Domain, Skill Tags, and *Featured / Hall of Fame* status.
- **FR-16 (`Core MVP`) — Rich Project Detail & Portfolio Share Page:** Display each published project on a clean, dedicated URL featuring sanitized dashboard visuals, structured case-study narrative, tools/skills badges, author attribution & digital badge, instructor endorsement note (if awarded), and one-click *"Copy Portfolio Link / Copy Social Post"* buttons.

### 6.6 Module F — Quality-Gated Incentives & Recognition
- **FR-17 (`Core MVP`) — Approval-Triggered Badges, Points & Leaderboard:** Automatically award the student a verifiable **Datapot Showcase Digital Badge** (e.g., *Power BI Builder*, *Fabric Architect*, *AI & Copilot Innovator*) and **Showcase Reward Points** strictly when a submission transitions to `Published` (preventing spam gaming), reflected on a course Hall of Fame / contributor recognition board and progress bar toward course voucher tiers.

### 6.7 Module G — Prototype Persona Switcher & Synthetic Sandbox
- **FR-18 (`Core MVP`) — Demo Role Switcher & Pre-Seeded Scenarios:** Include an instant in-app Demo Persona Switcher (*Student — Open Class*, *Student — Corporate Class*, *TA / Instructor Reviewer*, *Marketing / Admin Moderator*, *Public / Corporate HR Viewer*) pre-populated with realistic 100% synthetic Vietnamese projects across all lifecycle states so evaluators can verify every flow end-to-end immediately.

### 6.8 Submission Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Draft: Student enters rough notes & screenshots
    Draft --> AI_Preview: Local Simulated AI generates story & privacy scan
    AI_Preview --> Pending_Review: Student edits, applies blur masks & signs consent
    Pending_Review --> Revision_Requested: Moderator requests privacy/quality fix
    Revision_Requested --> AI_Preview: Student updates draft & re-confirms consent
    Pending_Review --> Published: Moderator approves (Badge & Points issued)
    Pending_Review --> Rejected: Spam / policy violation
    Published --> Unpublished: Student withdrawal or Admin takedown
```

---

## 7. Non-Functional Requirements

| ID | Category | Requirement Specification |
| :--- | :--- | :--- |
| **NFR-01** | **Privacy & Data Protection by Design** | No submission may enter `Published` status without (1) passing through the automated PII/confidentiality scan, (2) recording an explicit timestamped student consent event on the post-AI version, and (3) receiving explicit moderator approval. Raw dataset uploads (`.csv`, `.xlsx`, `.pbix`) must be rejected at the intake boundary. |
| **NFR-02** | **100% Synthetic Data Compliance** | All seeded profiles, enterprise names, financial metrics, project narratives, and dashboard screenshots packaged in the repository and database must be 100% synthetic, clearly labeled for demonstration, and free of real personal or corporate confidential data. |
| **NFR-03** | **Offline-Capable Deterministic AI Simulation** | The AI editorial writer, PII/confidential entity scanner, and screenshot redaction helper must run **100% locally without external LLM/Vision API keys or internet calls**. Given identical input parameters, the simulated AI pipeline must behave deterministically, return structured JSON outputs in **< 1.5 seconds** (with optional realistic UI progress feedback), and expose transparent prompt/rule logic for engineering inspection. |
| **NFR-04** | **Pluggable AI Provider Architecture** | Even though external AI APIs are disabled per assessment constraints, backend AI services must be encapsulated behind clean provider interfaces (`EditorialGenerator`, `PrivacyScanner`, `VisualRedactionAdvisor`) so Datapot could swap in Azure OpenAI / Claude / Copilot Studio in a future production deployment without changing domain workflows. |
| **NFR-05** | **Auditability & Consent Traceability** | Every state transition, student consent confirmation (including exact consent text version and attribution mode), privacy warning override, and moderator decision must be persisted in an immutable audit log queryable by Platform Administrators. |
| **NFR-06** | **Usability & Submission Speed** | The student submission and AI confirmation journey must require **≤ 4 steps** and allow an average user with prepared screenshots to complete submission in **≤ 4 minutes** on desktop browsers, using clear Vietnamese-first UI labels appropriate for Datapot learners. |
| **NFR-07** | **Visual Redaction Integrity** | When a user applies blur/mask regions to a project screenshot, the published public asset must serve a **permanently flattened/rasterized sanitized image** (never merely hiding sensitive pixels behind removable CSS overlays in the public DOM). |
| **NFR-08** | **Performance & Responsiveness** | Public showcase gallery filtering, search, and project detail rendering must respond in **< 300 ms** locally for datasets of up to 1,000 synthetic showcase projects. |
| **NFR-09** | **Zero External Integration Dependency** | The system must run completely standalone with zero runtime dependency on Microsoft 365, SharePoint, Power Automate, OAuth providers, external SMTP/chat webhooks, or third-party cloud storage. |
| **NFR-10** | **Reproducible Single-Command Deployment** | Evaluators must be able to launch the complete prototype (`frontend`, `backend`, local database, and seeded synthetic dataset) via `docker compose up --build` with zero paid credentials or external account setup. |

---

## 8. Assumptions

In accordance with the assessment's explicit allowance (*"Bạn được tự giả định những gì đề chưa nêu (quy mô học viên, hệ thống hiện có…)"*) while strictly avoiding invented external integrations, the following operational assumptions govern system sizing and workflow design:

### 8.1 Student Scale
- Datapot trains approximately **1,800–2,400 students per year** (~150–200 graduating learners per month) across **8–10 active cohorts per quarter** covering Power BI, Microsoft Fabric, SQL/Data Analytics, and AI & Copilot courses.
- Learner mix is assumed at roughly **65% Open Enrollment (`Lớp mở`, B2C)** and **35% Corporate Training (`Lớp doanh nghiệp`, B2B)** (typically 20–35 employees per enterprise cohort).

### 8.2 Submission Volume & Seasonality
- **Current Manual Baseline:** Fewer than **3%–5%** of students currently get their projects manually collected, edited, and published (~5–8 projects/month).
- **Projected MVP Volume:** With low-friction AI drafting and privacy redaction, voluntary participation is projected at **25%–35%** of graduates, yielding **40–70 submissions per month** (and ~30–50 approved publications/month).
- Traffic exhibits **end-of-cohort spikes** during capstone presentation weeks (roughly 15–25 submissions arriving within a 72-hour window at cohort completion), well within single-node web application capacity but requiring triage prioritization so moderators are not bottlenecked.

### 8.3 Admin & Internal Operational Users
- Internal moderation is operated by a lean cross-functional team of **15–25 staff accounts**:
  - **8–12 Teaching Assistants (`Trợ giảng`)** and **5–8 Instructors (`Giảng viên`)** performing rapid technical/authenticity checks alongside capstone grading.
  - **2–3 Marketing Specialists** handling final editorial polish, featured curation, and brand publishing.
  - **1–2 Platform Administrators** overseeing taxonomy, redaction rules, reward thresholds, and takedown governance.

### 8.4 Existing Datapot Systems (No Invented Integrations)
- Datapot is assumed to operate a standalone public marketing website and manage day-to-day class communications using standard standalone documents, folders, and chat channels—**with no automated API integration** into LMS, CRM, SSO, or Microsoft 365 assumed or invented.
- **Datapot Showcase** is therefore designed as a **self-contained web portal** that students access directly via link (e.g., shared at capstone wrap-up) and visitors browse directly as *"Góc sản phẩm học viên"*.

### 8.5 Demo Environment
- The evaluation environment runs locally via Docker Compose (or local Node/Python processes) without internet or third-party API dependencies.
- Authentication is represented by a deterministic **Demo Persona Switcher / Local Session** pre-loaded with synthetic learners, corporate trainees, TAs, Marketing moderators, and administrators so assessors can inspect every stakeholder viewpoint effortlessly.
- Uploaded and pre-seeded dashboard screenshots depict realistic **synthetic Vietnamese business scenarios** (e.g., fictional retail chains, synthetic logistics KPIs, mock Copilot HR assistants) containing intentional synthetic PII/financial tokens specifically designed to demonstrate automated redaction and human moderation.

---

## 9. Scope and Exclusions

### 9.1 Core MVP Features (In-Scope for Prototype Implementation)
1. **Guided Student Project Submission Wizard:** Course/cohort metadata, 3–5 rough bullet inputs, static screenshot upload + synthetic sample selector, and data-sensitivity self-declaration.
2. **Local Simulated AI Case-Study & Social Copy Generator:** Deterministic transformation of rough bullets into a structured Vietnamese showcase narrative (Challenge → Solution/Stack → Insights) plus copy-ready LinkedIn/Facebook summary, alongside inspectable prompt/template metadata.
3. **Automated Text Sensitivity Scanner & Redaction Assistant:** Rule/pattern detection of PII (emails, phones, IDs) and corporate confidentiality markers (company names, exact currency figures, internal URLs) with explainable `Low / Medium / High` Privacy Risk Score and one-click text masking.
4. **Interactive Screenshot Redaction (Blur/Mask) Tool:** Canvas-based region masking producing permanently flattened sanitized images so sensitive KPI cards, logos, or table columns cannot be leaked in browser DOMs.
5. **Student Preview, Inline Edit & Explicit Consent Gate:** Mandatory post-AI student review, inline story editing, attribution mode selection, and auditable publishing/IP consent attestation.
6. **Internal Moderation & Governance Dashboard:** Reviewer queue with risk filters, side-by-side audit view, Approve / Request Revision / Reject / Feature / Unpublish controls, and immutable audit log.
7. **Public *"Góc sản phẩm học viên"* Gallery & Portfolio Detail Pages:** Search, course/domain/featured filters, sanitized project story view, and one-click shareable portfolio link & social caption copy.
8. **Quality-Gated Recognition System:** Automatic issuance of verifiable Digital Showcase Badges, Showcase Points toward course milestones, and Course Hall of Fame / Featured filter upon moderator approval.
9. **Persona Switcher & Rich Synthetic Seed Dataset:** Ready-to-run synthetic Vietnamese dataset spanning Power BI, Microsoft Fabric, and AI & Copilot projects across all workflow states.

### 9.2 Nice-to-Have Features (Secondary Enhancements / Stretch Scope)
1. **Corporate B2B Cohort Digest View:** Dedicated read-only summary view for Corporate HR / L&D showing aggregated cohort capability outcomes with enforced enterprise anonymization.
2. **Multi-Tone Social Export Variants:** Toggle between *LinkedIn Professional*, *Facebook Storytelling*, and *CV Project Bullet* copy formats.
3. **Automated Quality Completeness Pre-Check:** Pre-submission rubric scoring whether the student explained the problem, method, and insight clearly before queuing for human review.
4. **Moderator Analytics Snapshot:** Lightweight operational KPIs inside the admin panel (total submissions, approval rate, privacy flags caught, median review turnaround, breakdown by course track).
5. **Student Portfolio Profile Card:** Consolidated graduate profile showing multiple earned badges and published showcases across courses.

### 9.3 Out-of-Scope Features (Explicit Exclusions)
1. **Live External AI / Cloud Vision APIs:** No live calls to OpenAI, Azure OpenAI, Anthropic Claude, Google Gemini, or cloud OCR services (*excluded per constraint: No real AI APIs*).
2. **External Platform Integrations:** No live integration with Microsoft Forms, Power Automate, SharePoint, Copilot Studio, Zapier/Make/n8n, LMS databases, CRM systems, OAuth/Entra ID SSO, email servers, or direct LinkedIn/Facebook posting APIs (*excluded per constraint: No external integrations*).
3. **Interactive Live BI Embeds or Raw File Hosting:** Hosting downloadable `.pbix` files, `.csv`/`.xlsx` datasets, or live Power BI `Publish-to-Web` iframes is explicitly excluded because underlying data tables inside live BI models pose severe corporate data-leakage risk.
4. **Financial E-Commerce & Voucher Settlement:** Showcase reward points and course discount milestones are tracked within the prototype recognition ledger, without real payment gateway or billing ERP integration.
5. **Real Personal or Corporate Data Processing:** Storing or processing real student PII or real enterprise client documents is strictly excluded (*100% synthetic data only*).

---

## 10. Key Success Metrics

Success is evaluated across two horizons: **(A) Immediate Prototype Validation Metrics** (verifiable directly inside the assessment demo) and **(B) Post-Deployment Business KPIs** (how Datapot measures production ROI).

| Metric Category | KPI Name | Current Manual Baseline | Target Benchmark | Measurement Method |
| :--- | :--- | :--- | :--- | :--- |
| **North Star** | **Approved Monthly Published Showcases** | ~5–8 / month | **30–50 / month** (5x–6x lift) | Count of submissions reaching `Published` status per 30-day cycle. |
| **Student Adoption** | **Cohort Project Submission Rate** | < 5% of graduates | **≥ 25%–30%** of graduates | `Unique students submitting ≥ 1 project / Total graduating cohort students`. |
| **UX Friction** | **Median Student Submission Time** | ~60–120 mins (manual writing) | **≤ 4 minutes** (form → consent) | Median elapsed time from form start to `Pending_Review` submission. |
| **AI Utility** | **AI Draft Confirmation Rate** | N/A (100% manual rewrite) | **≥ 80%** confirmed with minor edits | `% of AI-generated previews confirmed by students without abandoning flow`. |
| **Operational Efficiency** | **Internal Staff Effort per Published Post** | ~120–180 mins / project | **≤ 10 minutes / project** (>90% savings) | Median active moderator review duration + revision cycles per published post. |
| **Moderation SLA** | **Time-to-Publish Turnaround** | 1–3 weeks (ad-hoc chasing) | **≤ 48 business hours** | Median duration from student `Pending_Review` timestamp to `Published`. |
| **Data Safety (Critical)** | **Unauthorized PII / Corporate Data Leaks** | Unmeasured manual risk | **0 incidents** (Zero tolerance) | Post-publish audit defects or corporate/student confidentiality takedown reports. |
| **Guardrail Efficacy** | **Synthetic Sensitivity Pre-Catch Rate** | 0% automated | **≥ 95%** of seeded test tokens flagged | `% of synthetic PII/confidential markers detected automatically in test suite`. |
| **Content Quality** | **First-Pass Moderation Approval Rate** | N/A | **70%–85%** approved (healthy bar) | `Approved submissions / Total moderated submissions` (flags spam if too low, rubber-stamping if 100%). |
| **Organic Amplification** | **Author Social Share Action Rate** | Low / untracked | **≥ 50%** of published authors | `% of published projects where author triggers Copy Social Post / Share Portfolio Link`. |

---

## 11. Business Risks & Mitigation Matrix

Deploying an AI-assisted UGC and showcase platform in an analytics training business introduces distinct legal, reputational, quality, and operational risks. Every risk factor below is mitigated directly within the system's functional and governance design.

| Risk Domain | Concrete Threat Scenario at Datapot | Likelihood / Impact | Built-in Product & Operational Mitigations |
| :--- | :--- | :--- | :--- |
| **1. Confidential Company Information** | A B2B corporate trainee or employed B2C analyst submits a Power BI dashboard or narrative revealing real revenue numbers, profit margins, client names, SKU pricing, or internal Fabric table schemas—breaching employer NDAs and damaging Datapot's B2B reputation. | **High Likelihood / Critical Impact** | **1.** Strictly block raw `.pbix` / `.xlsx` / `.csv` uploads (static images only).<br>**2.** Automated text scanner detects corporate legal names, currency figures, and confidential markers before submission.<br>**3.** Interactive rasterized **Screenshot Blur Tool** masks sensitive KPI cards/logos permanently.<br>**4.** Dedicated **Corporate Cohort Mode** defaults attribution to anonymized industry framing and forces elevated moderator scrutiny.<br>**5.** Instant one-click **Emergency Takedown / Unpublish** button for Admins. |
| **2. Personal Information (PII)** | HR analytics, CRM segmentation, or Copilot chat screenshots accidentally expose real employee names, emails, phone numbers, or national ID numbers, creating privacy compliance liability (e.g., Vietnam Personal Data Protection Decree 13/2023/NĐ-CP). | **Medium-High Likelihood / Critical Impact** | **1.** Deterministic PII detector scans text for emails, VN/international phone patterns, ID numbers, and personal record patterns, offering one-click redaction.<br>**2.** Mandatory PII safety checklist item during student consent and moderator review.<br>**3.** Prototype enforces 100% synthetic data across all seeded scenarios. |
| **3. Copyright & Ownership of Student Projects** | Disputes arise over whether the student, their corporate employer, or Datapot owns the showcased report/AI workflow—or a student submits a copied template/classmate's dashboard claiming full credit. | **Medium Likelihood / High Impact** | **1.** Explicit IP clause in consent terms: **Student retains full ownership** of their original project; Datapot receives only a **non-exclusive, revocable display & promotional license**.<br>**2.** Mandatory originality attestation + distinction between course starter datasets and custom work.<br>**3.** TA/Instructor roster verification confirms the submitter actually built the capstone in that cohort. |
| **4. Student Publishing Consent** | An AI-rewritten post alters a student's intended meaning or discloses their employer without final sign-off, eroding learner trust; or an alumnus later changes employers and needs their public post removed. | **Medium Likelihood / High Impact** | **1.** **Post-AI Human-in-the-Loop Consent:** Students never pre-approve a blank check—they inspect and edit the *exact* AI-generated narrative and blurred visuals *before* signing consent.<br>**2.** Granular attribution toggle (*Full Profile* vs. *Anonymized Company/Surname*).<br>**3.** Immutable consent audit record (timestamp, version, approved snapshot) + self-service **Withdraw Consent / Unpublish** control. |
| **5. Content Quality & AI Hallucination** | Reward points tempt students to submit shallow, broken charts ("incentive farming"), OR the AI writer invents exaggerated business impact metrics (e.g., *"saved $200K"*) not present in the student's notes, harming Datapot's technical credibility. | **Medium-High Likelihood / Medium-High Impact** | **1.** **Strict Grounded AI Drafting:** Simulated AI restructures only supplied facts and inserts explicit `[Optional: Add impact metric]` prompts rather than inventing numbers.<br>**2.** **Approval-Gated Incentives:** Digital badges, points, and Hall of Fame visibility are awarded **only after moderator approval**, eliminating spam ROI.<br>**3.** Minimum input completeness rules + TA/Instructor *"Instructor Pick"* curation tier. |
| **6. Moderation Workload Surge** | When multiple cohorts finish capstones simultaneously, 40–60 submissions arrive within a few days, shifting the bottleneck from manual writing to an overwhelmed review queue. | **Medium Likelihood / Medium Impact** | **1.** **Automated Risk & Quality Triage:** Submissions using public/synthetic datasets with `Low` privacy risk score enter a fast-track lane reviewable in < 3 minutes.<br>**2.** Distributed workflow: TAs verify authenticity during routine capstone grading while Marketing performs rapid final publish clicks.<br>**3.** Standardized one-click revision feedback templates eliminate custom back-and-forth messaging. |
