# Formal Submission State Machine — Datapot Showcase

- **Document ID:** `SM-DATAPOT-SHOWCASE-03`
- **Author Role:** Senior Solution Architect & Backend Architect
- **Companion Documents:** `docs/ARCHITECTURE.md`, `docs/DATABASE_DESIGN.md`, `docs/API_DESIGN.md`, `docs/SECURITY_DESIGN.md`

---

## 1. Purpose & Architectural Enforcement

Every project submission in **Datapot Showcase** is governed by a deterministic Finite-State Machine (FSM) enforced centrally in `backend/app/services/state_machine.py` and backed by relational constraints in PostgreSQL (`project_submissions`, `student_consents`, `admin_moderations`, and `publication_records`).

No API endpoint may mutate `project_submissions.status` directly; all lifecycle changes execute through guarded state transition methods inside a single ACID database transaction that simultaneously appends an immutable record to `admin_moderations`.

---

## 2. Canonical States

| State Enum | UI Badge | Content Editable? | Publicly Visible? | Description |
| :--- | :--- | :---: | :---: | :--- |
| `DRAFT` | Draft | Yes (`STUDENT` owner) | No | Initial raw metadata, guided notes, and static screenshots saved; Simulated AI not yet executed. |
| `AI_GENERATED` | AI Draft Ready | Yes (`STUDENT` owner) | No | Simulated AI generated titles, 4-part story, social caption, privacy findings, and quality score; awaiting student review, masking, and consent. |
| `PENDING_REVIEW` | Pending Review | **Locked** | No | Student cleared all `CRITICAL` privacy findings, signed a versioned `student_consents` record, and entered the Admin Moderation Queue. |
| `REVISION_REQUESTED` | Needs Revision | Yes (`STUDENT` owner) | No | Admin returned submission with structured feedback. Editing unlocked; prior consent superseded upon edit. |
| `APPROVED` | Approved | **Locked** | No | Admin verified quality, privacy compliance, and active student consent; cleared for publication. |
| `PUBLISHED` | Published | **Locked** | **Yes** | Live in Public Showcase (*"Góc sản phẩm học viên"*); active `publication_records` row exists; Digital Badge & `+100` points awarded idempotently on first publish. |
| `REJECTED` | Rejected | **Locked (Terminal)** | No | Permanently declined by Admin with documented reason; awards `0` points/badges and can never transition to `APPROVED` or `PUBLISHED`. |
| `UNPUBLISHED` | Unpublished | **Locked** | No | Previously `PUBLISHED` item removed from Public Showcase via Admin takedown or Student consent withdrawal (`publication_records.is_active = FALSE`). |

---

## 3. State Machine Diagram

```mermaid
stateDiagram-v2
    [*] --> DRAFT: T01 Create Project (STUDENT)

    DRAFT --> DRAFT: T02 Update Raw Notes / Images (STUDENT)
    DRAFT --> AI_GENERATED: T03 Run Simulated AI Engine (STUDENT)

    AI_GENERATED --> AI_GENERATED: T04 Edit Story / Mask Findings / Re-Scan (STUDENT)
    AI_GENERATED --> PENDING_REVIEW: T05 Approve Content & Sign Consent (STUDENT)\n[Guard: 0 CRITICAL findings + 3 Consent flags + Hash match]

    PENDING_REVIEW --> DRAFT: T06 Withdraw Before Review (STUDENT)
    PENDING_REVIEW --> APPROVED: T07 Approve Submission (ADMIN)\n[Guard: Active Consent + 0 CRITICAL findings]
    PENDING_REVIEW --> REVISION_REQUESTED: T08 Request Revision (ADMIN)\n[Guard: Reason + Note required]
    PENDING_REVIEW --> REJECTED: T09 Reject Submission (ADMIN)\n[Guard: Reason + Note required]

    REVISION_REQUESTED --> REVISION_REQUESTED: T10 Edit / Mask / Re-Run AI (STUDENT)
    REVISION_REQUESTED --> PENDING_REVIEW: T11 Re-Approve & Sign Consent v(N+1) (STUDENT)\n[Guard: 0 CRITICAL findings + 3 Consent flags + New Hash]

    APPROVED --> PUBLISHED: T12 Publish to Showcase (ADMIN)\n[Guard: Active Student Consent + Approval Moderation ID]
    APPROVED --> REVISION_REQUESTED: T13 Return for Revision (ADMIN)\n[Guard: Feedback Note required]

    PUBLISHED --> UNPUBLISHED: T14a Admin Takedown (ADMIN, reason required)\nT14b Withdraw Consent (STUDENT, revokes active consent)

    UNPUBLISHED --> APPROVED: T15 Restore to Approved (ADMIN)\n[Guard: Student Consent still active (not withdrawn)]

    REJECTED --> [*]
```

> [!NOTE]
> **Atomic Demo Convenience Action (`Approve & Publish`):** When an `ADMIN` invokes `"Approve & Publish"` on a compliant `PENDING_REVIEW` submission, the backend executes **`T07` (`PENDING_REVIEW` → `APPROVED`) followed immediately by `T12` (`APPROVED` → `PUBLISHED`)** inside a single database transaction—validating every guard of both transitions and recording both `APPROVE` and `PUBLISH` rows in `admin_moderations`.

---

## 4. Formal Valid Transition Specification

| ID | From State | Command / Event | Allowed Actor | Mandatory Pre-Condition Guards | Atomic Side Effects | To State |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `T01` | *(None)* | `CREATE_PROJECT` | `STUDENT` | Valid `course_id`, valid persona | Insert `projects`, `project_submissions` (`DRAFT`), audit row `CREATE_DRAFT` | `DRAFT` |
| `T02` | `DRAFT` | `UPDATE_RAW_PROJECT` | `STUDENT` (Owner) | Caller `student_id == project.student_id` | Update raw notes/tags/images (`≤ 3` valid raster images) | `DRAFT` |
| `T03` | `DRAFT` | `SIMULATE_AI` | `STUDENT` (Owner) | All 3 raw note fields `≥ 20` chars; `≥ 1` image attached | Run Python Simulator; upsert `generated_contents`; replace `privacy_findings`; update `privacy_risk_level` & `quality_score`; log `RUN_AI` | `AI_GENERATED` |
| `T04` | `AI_GENERATED` | `EDIT_OR_MASK_CONTENT` | `STUDENT` (Owner) | Caller owns submission | Update `generated_contents` & `content_hash`; refresh `privacy_findings`, `privacy_risk_level`, `quality_score` | `AI_GENERATED` |
| `T05` | `AI_GENERATED` | `SUBMIT_STUDENT_CONSENT` | `STUDENT` (Owner) | 1) `COUNT(privacy_findings WHERE severity='CRITICAL' AND resolution_status='OPEN') == 0`<br>2) `len(screenshots) >= 1`<br>3) All 3 consent booleans `== True`<br>4) Payload `content_hash == generated_contents.content_hash` | Deactivate any prior consents; insert `student_consents` (`version = 1`, `is_active = True`); set `submitted_at = NOW()`; log `SUBMIT_CONSENT` | `PENDING_REVIEW` |
| `T06` | `PENDING_REVIEW` | `WITHDRAW_TO_DRAFT` | `STUDENT` (Owner) | Caller owns submission | Mark active `student_consents.is_active = False`; log `WITHDRAW_TO_DRAFT` | `DRAFT` |
| `T07` | `PENDING_REVIEW` | `ADMIN_APPROVE` | `ADMIN` | 1) Active `student_consents` exists with `approved_content_hash == generated_contents.content_hash`<br>2) `0` `OPEN` `CRITICAL` privacy findings | Set `reviewed_at = NOW()`; insert `admin_moderations` (`APPROVE`) | `APPROVED` |
| `T08` | `PENDING_REVIEW` | `ADMIN_REQUEST_REVISION` | `ADMIN` | Non-empty `reason_category` and `note` (`≥ 10` chars) | Store `latest_feedback = note`; mark prior `student_consents.is_active = False`; increment `revision_number`; log `REQUEST_REVISION` | `REVISION_REQUESTED` |
| `T09` | `PENDING_REVIEW` | `ADMIN_REJECT` | `ADMIN` | Non-empty `reason_category` and `note` (`≥ 10` chars) | Store `latest_feedback = note`; set `reviewed_at = NOW()`; log `REJECT` | `REJECTED` |
| `T10` | `REVISION_REQUESTED` | `EDIT_OR_MASK_OR_RESIMULATE` | `STUDENT` (Owner) | Caller owns submission | Update content/images, recompute `content_hash`, refresh findings & quality score | `REVISION_REQUESTED` |
| `T11` | `REVISION_REQUESTED` | `RESUBMIT_STUDENT_CONSENT` | `STUDENT` (Owner) | Same 4 guards as `T05` | Insert new `student_consents` (`version = prev + 1`, `is_active = True`); clear stale warning state; log `SUBMIT_CONSENT` | `PENDING_REVIEW` |
| `T12` | `APPROVED` | `ADMIN_PUBLISH` | `ADMIN` | 1) Active `student_consents` (`is_active = True`, `withdrawn_at IS NULL`)<br>2) Latest `APPROVE` moderation record exists<br>3) `0` `OPEN` `CRITICAL` findings | Upsert `publication_records` (`is_active = True`, `consent_id`, `approval_moderation_id`); if `projects.reward_granted == False`, set `True` & add `+100` `students.showcase_points`; log `PUBLISH` | `PUBLISHED` |
| `T13` | `APPROVED` | `ADMIN_RETURN_REVISION` | `ADMIN` | Non-empty `reason_category` and `note` | Store `latest_feedback`; mark active `student_consents.is_active = False`; increment `revision_number`; log `REQUEST_REVISION` | `REVISION_REQUESTED` |
| `T14a` | `PUBLISHED` | `ADMIN_UNPUBLISH` | `ADMIN` | Non-empty takedown `note` | Set `publication_records.is_active = False`, `unpublished_at = NOW()`, `unpublish_reason = note`; log `UNPUBLISH` | `UNPUBLISHED` |
| `T14b` | `PUBLISHED` | `STUDENT_WITHDRAW_CONSENT` | `STUDENT` (Owner) | Caller owns submission | Set `student_consents.is_active = False`, `withdrawn_at = NOW()`; set `publication_records.is_active = False`, `unpublished_at = NOW()`; log `UNPUBLISH` | `UNPUBLISHED` |
| `T15` | `UNPUBLISHED` | `ADMIN_RESTORE_APPROVED` | `ADMIN` | Active `student_consents` exists with `is_active == True` AND `withdrawn_at IS NULL` | Log `RESTORE_APPROVED` | `APPROVED` |

---

## 5. Invalid Transitions & Guard Error Codes

Any transition request not listed in Section 4 is rejected before database mutation:

| Attempted Transition / Action | Actor | HTTP Status | Domain Error Code | Enforcement Layer |
| :--- | :--- | :---: | :--- | :--- |
| `STUDENT` calls `/admin/submissions/{id}/approve`, `/reject`, `/request-revision`, or `/publish` | `STUDENT` | `403` | `FORBIDDEN_ADMIN_REQUIRED` | FastAPI RBAC Dependency (`require_admin`) |
| `Student B` edits or approves `Student A`'s submission | `STUDENT` | `403` | `FORBIDDEN_NOT_OWNER` | Ownership Guard (`verify_submission_owner`) |
| `ADMIN` edits narrative text or images on any submission | `ADMIN` | `403` | `ADMIN_CONTENT_EDIT_FORBIDDEN` | Endpoint restricted to `STUDENT` owner + editable states |
| Edit content when status is `PENDING_REVIEW`, `APPROVED`, `PUBLISHED`, or `REJECTED` | `STUDENT` | `409` | `SUBMISSION_LOCKED_FOR_EDIT` | `StateMachine.assert_editable(status)` |
| `DRAFT` → `PENDING_REVIEW` (skipping `SIMULATE_AI`) | `STUDENT` | `409` | `AI_SIMULATION_REQUIRED` | `StateMachine.validate_transition()` |
| `AI_GENERATED` → `PENDING_REVIEW` with `≥ 1` `OPEN` `CRITICAL` privacy finding | `STUDENT` | `422` | `UNRESOLVED_CRITICAL_PRIVACY_FINDINGS` | Consent Service pre-condition guard |
| `AI_GENERATED` → `PENDING_REVIEW` with missing consent booleans or stale `content_hash` | `STUDENT` | `422` | `INVALID_OR_STALE_STUDENT_CONSENT` | Pydantic validator + hash comparison |
| `DRAFT` / `AI_GENERATED` / `REVISION_REQUESTED` → `APPROVED` or `PUBLISHED` | `ADMIN` | `409` | `STUDENT_CONSENT_SUBMISSION_REQUIRED` | `StateMachine` + DB FK `publication_records.consent_id` |
| `REJECTED` → `DRAFT`, `PENDING_REVIEW`, `APPROVED`, or `PUBLISHED` | `ADMIN` / `STUDENT` | `409` | `TERMINAL_REJECTED_STATE` | `StateMachine` (`REJECTED` has zero outbound edges) |
| `UNPUBLISHED` (student-withdrawn consent) → `APPROVED` or `PUBLISHED` | `ADMIN` | `403` | `STUDENT_CONSENT_REVOKED` | Consent active check (`withdrawn_at IS NULL`) |

---

## 6. Proof of Mandatory Governance Invariants

### Invariant 1: Students Cannot Approve Admin Moderation
- **Mechanism:** All moderation and publication routes (`/api/v1/admin/*`) depend on `require_role(Role.ADMIN)`. Furthermore, `StateMachine.ALLOWED_ACTORS` maps `T07` (`APPROVE`), `T08` (`REQUEST_REVISION`), `T09` (`REJECT`), `T12` (`PUBLISH`), and `T15` (`RESTORE_APPROVED`) exclusively to `Role.ADMIN`. Any `STUDENT` persona request fails immediately with `403 FORBIDDEN_ADMIN_REQUIRED`.

### Invariant 2: Admins Cannot Publish Without Student Consent
- **Triple-Layer Defense:**
  1. **State Machine Layer:** `ADMIN_APPROVE` (`T07`) and `ADMIN_PUBLISH` (`T12`) are only reachable from `PENDING_REVIEW` / `APPROVED`, which can only be entered via `T05` / `T11` (`SUBMIT_STUDENT_CONSENT`).
  2. **Content Hash Integrity Check:** `T07` and `T12` verify that an active `student_consents` row exists where `is_active == True`, `withdrawn_at IS NULL`, and `approved_content_hash == generated_contents.content_hash`.
  3. **Database Schema Constraint:** `publication_records.consent_id` is a `NOT NULL` foreign key referencing `student_consents(id)` (`ON DELETE RESTRICT`), and `student_consents` carries SQL `CHECK` constraints requiring all three consent booleans to be `TRUE`.

### Invariant 3: Unapproved Projects Cannot Appear in the Public Gallery
- **Dual-Condition Query Filter:** Every public gallery query (`gallery_service.py`) joins `projects` → `project_submissions` → `publication_records` → `student_consents` with a hard predicate:
  ```sql
  WHERE project_submissions.status = 'PUBLISHED'
    AND publication_records.is_active = TRUE
    AND student_consents.is_active = TRUE
  ```
- Any project in `DRAFT`, `AI_GENERATED`, `PENDING_REVIEW`, `REVISION_REQUESTED`, `APPROVED`, `REJECTED`, or `UNPUBLISHED` is structurally invisible to gallery list, highlight, search, and detail endpoints (returning `404 Not Found` on direct slug/ID lookup).

### Invariant 4: Rejected Projects Cannot Be Published
- **Terminal State Enforcement:** `REJECTED` has **zero outbound transitions** in `StateMachine.TRANSITIONS`. Attempting `ADMIN_APPROVE` or `ADMIN_PUBLISH` on a `REJECTED` record throws `409 TERMINAL_REJECTED_STATE`, and `publication_records` creation is blocked whenever `submission.status != 'APPROVED'`.
