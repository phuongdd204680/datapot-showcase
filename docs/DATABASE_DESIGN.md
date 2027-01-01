# Database Design — Datapot Showcase

- **Document ID:** `DB-DATAPOT-SHOWCASE-03`
- **Author Role:** Senior Solution Architect & Backend Architect
- **Target Engine:** PostgreSQL 16 (Local Docker) · 100% Neon Serverless PostgreSQL Compatible
- **ORM Layer:** SQLAlchemy 2.0 Declarative Mapped Models

---

## 1. Schema Design Principles & Neon Compatibility

1. **Zero Unnecessary Tables:** The schema consists of **exactly 9 normalized tables** corresponding 1-to-1 with the core domain entities: `courses`, `students`, `projects`, `project_submissions`, `generated_contents`, `privacy_findings`, `student_consents`, `admin_moderations`, and `publication_records`.
2. **100% Neon-Compatible PostgreSQL:**
   - Uses built-in `gen_random_uuid()` (native in PostgreSQL 13+ and Neon without requiring `pgcrypto` or superuser extensions).
   - Uses standard `TIMESTAMPTZ` (UTC), `JSONB` (for ordered screenshot metadata, tag arrays, and rubric sub-scores), and declarative `CHECK` constraints instead of brittle custom PostgreSQL `ENUM` types (simplifying zero-downtime migrations on Neon and local Docker alike).
   - Works out-of-the-box over Neon's PgBouncer connection pooler (`?sslmode=require`, `pool_pre_ping=True`).
3. **Database-Enforced Governance Invariants:**
   - `student_consents` enforces `CHECK` constraints requiring all three consent flags (`confirmed_ip_ownership`, `confirmed_data_sanitized`, `confirmed_publish_approval`) to be `TRUE`.
   - `publication_records` enforces `NOT NULL` foreign keys to both `student_consents(id)` and `admin_moderations(id)`, making it structurally impossible at the database layer to publish a project without student consent and admin approval.

---

## 2. Entity Relationship Diagram

```mermaid
erDiagram
    courses ||--o{ projects : "categorizes"
    students ||--o{ projects : "creates"
    students ||--o{ project_submissions : "submits"
    students ||--o{ student_consents : "signs"
    projects ||--|| project_submissions : "tracks_active_workflow"
    projects ||--o| publication_records : "exposes_publicly"
    project_submissions ||--o| generated_contents : "stores_ai_and_edited_draft"
    project_submissions ||--o{ privacy_findings : "flags_sensitive_spans"
    project_submissions ||--o{ student_consents : "versions_consent"
    project_submissions ||--o{ admin_moderations : "records_audit_trail"
    project_submissions ||--o| publication_records : "publishes_from"
    student_consents ||--o{ publication_records : "authorizes"
    admin_moderations ||--o{ publication_records : "approves"

    courses {
        uuid id PK
        varchar code UK
        varchar name
        varchar category_slug UK
        varchar badge_code
        varchar badge_name
        integer display_order
        boolean is_active
        timestamptz created_at
    }

    students {
        uuid id PK
        varchar persona_key UK
        varchar full_name
        varchar email UK
        varchar cohort_type
        varchar cohort_code
        varchar job_title
        varchar company_label
        integer showcase_points
        timestamptz created_at
        timestamptz updated_at
    }

    projects {
        uuid id PK
        uuid student_id FK
        uuid course_id FK
        varchar slug UK
        varchar industry_domain
        jsonb tools_tags
        varchar data_origin
        varchar attribution_mode
        text raw_problem_note
        text raw_approach_note
        text raw_insights_note
        jsonb screenshots
        boolean reward_granted
        timestamptz created_at
        timestamptz updated_at
    }

    project_submissions {
        uuid id PK
        uuid project_id FK
        uuid student_id FK
        varchar status
        integer revision_number
        varchar privacy_risk_level
        integer quality_score
        jsonb quality_breakdown
        jsonb improvement_recommendations
        text latest_feedback
        timestamptz submitted_at
        timestamptz reviewed_at
        timestamptz created_at
        timestamptz updated_at
    }

    generated_contents {
        uuid id PK
        uuid submission_id FK
        jsonb title_candidates
        varchar selected_title
        text executive_summary
        text challenge_section
        text solution_section
        text insights_section
        text social_caption
        varchar content_hash
        varchar engine_version
        boolean is_student_edited
        timestamptz generated_at
        timestamptz updated_at
    }

    privacy_findings {
        uuid id PK
        uuid submission_id FK
        varchar field_name
        varchar rule_code
        varchar severity
        varchar matched_excerpt
        varchar replacement_token
        integer char_start
        integer char_end
        varchar resolution_status
        timestamptz resolved_at
        timestamptz created_at
    }

    student_consents {
        uuid id PK
        uuid submission_id FK
        uuid student_id FK
        integer consent_version
        boolean confirmed_ip_ownership
        boolean confirmed_data_sanitized
        boolean confirmed_publish_approval
        varchar approved_attribution_mode
        varchar approved_content_hash
        boolean is_active
        timestamptz withdrawn_at
        text withdrawal_reason
        timestamptz consented_at
    }

    admin_moderations {
        uuid id PK
        uuid submission_id FK
        varchar actor_persona_key
        varchar actor_name
        varchar actor_role
        varchar action
        varchar from_status
        varchar to_status
        varchar reason_category
        text note
        timestamptz created_at
    }

    publication_records {
        uuid id PK
        uuid submission_id FK
        uuid project_id FK
        uuid consent_id FK
        uuid approval_moderation_id FK
        varchar public_slug UK
        boolean is_active
        boolean is_highlighted
        varchar badge_code
        varchar published_by
        timestamptz published_at
        timestamptz unpublished_at
        text unpublish_reason
        timestamptz updated_at
    }
```

---

## 3. Detailed Table Specifications

### 3.1 `courses`
Catalog of Datapot's training tracks and their associated digital showcase badge metadata.

| Column | Data Type | Nullable | Default / Key | Description |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `UUID` | `NOT NULL` | `PK`, `gen_random_uuid()` | Primary key |
| `code` | `VARCHAR(32)` | `NOT NULL` | `UNIQUE` | Canonical code (`POWER_BI`, `FABRIC`, `AI_COPILOT`, `DATA_ANALYTICS`) |
| `name` | `VARCHAR(120)` | `NOT NULL` | — | Display name (e.g., *Power BI & Business Intelligence*) |
| `category_slug` | `VARCHAR(64)` | `NOT NULL` | `UNIQUE` | URL-safe filter slug (`power-bi`, `microsoft-fabric`, `ai-copilot`, `data-analytics`) |
| `description` | `TEXT` | `NULL` | — | Short track summary for Public Showcase tabs |
| `badge_code` | `VARCHAR(64)` | `NOT NULL` | — | Issued badge identifier (e.g., `BADGE_PBI_BUILDER`) |
| `badge_name` | `VARCHAR(120)` | `NOT NULL` | — | Human-readable badge title |
| `display_order` | `INTEGER` | `NOT NULL` | `0` | Sort order in navigation tabs |
| `is_active` | `BOOLEAN` | `NOT NULL` | `TRUE` | Active availability flag |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Creation timestamp |

- **Primary Key:** `pk_courses (id)`
- **Foreign Keys:** None
- **Constraints:** `uq_courses_code UNIQUE (code)`, `uq_courses_slug UNIQUE (category_slug)`
- **Indexes:** `idx_courses_active_order ON courses (is_active, display_order)`

---

### 3.2 `students`
Synthetic learner profiles (`OPEN` and `CORPORATE` cohorts) mapped to Demo Persona Switcher keys and tracking Showcase Points.

| Column | Data Type | Nullable | Default / Key | Description |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `UUID` | `NOT NULL` | `PK`, `gen_random_uuid()` | Primary key |
| `persona_key` | `VARCHAR(64)` | `NOT NULL` | `UNIQUE` | Demo switcher identifier (e.g., `student-open-01`, `student-corp-01`) |
| `full_name` | `VARCHAR(120)` | `NOT NULL` | — | Synthetic Vietnamese learner name |
| `email` | `VARCHAR(255)` | `NOT NULL` | `UNIQUE` | Synthetic email (`minh.anh@demo.datapot.vn`) |
| `cohort_type` | `VARCHAR(20)` | `NOT NULL` | — | `'OPEN'` (*Lớp mở*) or `'CORPORATE'` (*Lớp doanh nghiệp*) |
| `cohort_code` | `VARCHAR(32)` | `NOT NULL` | — | Class batch identifier (e.g., `PBI-K42`, `FAB-DN-08`) |
| `job_title` | `VARCHAR(120)` | `NULL` | — | Learner role title (e.g., *Business Analyst*) |
| `company_label` | `VARCHAR(160)` | `NULL` | — | Synthetic employer name (hidden publicly when `ANONYMIZED_ORG`) |
| `showcase_points` | `INTEGER` | `NOT NULL` | `0` | Accumulated points (`+100` per first-published project) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Last update timestamp |

- **Primary Key:** `pk_students (id)`
- **Foreign Keys:** None
- **Constraints:**
  - `uq_students_persona_key UNIQUE (persona_key)`
  - `uq_students_email UNIQUE (email)`
  - `chk_students_cohort_type CHECK (cohort_type IN ('OPEN', 'CORPORATE'))`
  - `chk_students_points_nonneg CHECK (showcase_points >= 0)`
- **Indexes:** `idx_students_cohort_type ON students (cohort_type)`

---

### 3.3 `projects`
Core student learning artifact storing raw guided notes, domain tags, attribution preference, sanitized screenshot manifest, and idempotent reward flag.

| Column | Data Type | Nullable | Default / Key | Description |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `UUID` | `NOT NULL` | `PK`, `gen_random_uuid()` | Primary key |
| `student_id` | `UUID` | `NOT NULL` | `FK -> students(id)` | Owning student |
| `course_id` | `UUID` | `NOT NULL` | `FK -> courses(id)` | Associated Datapot course |
| `slug` | `VARCHAR(180)` | `NOT NULL` | `UNIQUE` | Stable URL slug base |
| `industry_domain` | `VARCHAR(80)` | `NOT NULL` | — | Business domain (e.g., `Retail & E-Commerce`) |
| `tools_tags` | `JSONB` | `NOT NULL` | `'[]'::jsonb` | Array of 1–6 skill/tool strings (`["DAX", "Star Schema"]`) |
| `data_origin` | `VARCHAR(32)` | `NOT NULL` | `'SYNTHETIC_PUBLIC'` | `'SYNTHETIC_PUBLIC'` or `'ANONYMIZED_WORKPLACE'` |
| `attribution_mode` | `VARCHAR(32)` | `NOT NULL` | `'FULL_PROFILE'` | `'FULL_PROFILE'` or `'ANONYMIZED_ORG'` |
| `raw_problem_note` | `TEXT` | `NOT NULL` | `''` | Student's guided note 1: Business problem / goal |
| `raw_approach_note` | `TEXT` | `NOT NULL` | `''` | Student's guided note 2: Approach & tools |
| `raw_insights_note` | `TEXT` | `NOT NULL` | `''` | Student's guided note 3: Insights / learnings |
| `screenshots` | `JSONB` | `NOT NULL` | `'[]'::jsonb` | Ordered array (max 3) of `{id, filename, url, is_redacted, caption}` |
| `reward_granted` | `BOOLEAN` | `NOT NULL` | `FALSE` | Ensures badge & `+100` points are awarded at most once |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Last update timestamp |

- **Primary Key:** `pk_projects (id)`
- **Foreign Keys:**
  - `fk_projects_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE RESTRICT`
  - `fk_projects_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE RESTRICT`
- **Constraints:**
  - `uq_projects_slug UNIQUE (slug)`
  - `chk_projects_data_origin CHECK (data_origin IN ('SYNTHETIC_PUBLIC', 'ANONYMIZED_WORKPLACE'))`
  - `chk_projects_attribution CHECK (attribution_mode IN ('FULL_PROFILE', 'ANONYMIZED_ORG'))`
  - `chk_projects_screenshots_max CHECK (jsonb_typeof(screenshots) = 'array' AND jsonb_array_length(screenshots) <= 3)`
  - `chk_projects_tags_array CHECK (jsonb_typeof(tools_tags) = 'array')`
- **Indexes:**
  - `idx_projects_student ON projects (student_id, updated_at DESC)`
  - `idx_projects_course_domain ON projects (course_id, industry_domain)`
  - `idx_projects_tools_tags_gin ON projects USING GIN (tools_tags)`

---

### 3.4 `project_submissions`
Tracks the formal submission workflow state machine, privacy risk summary, 0–100 quality rubric score, and latest moderator revision/rejection feedback.

| Column | Data Type | Nullable | Default / Key | Description |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `UUID` | `NOT NULL` | `PK`, `gen_random_uuid()` | Primary key |
| `project_id` | `UUID` | `NOT NULL` | `UNIQUE`, `FK -> projects(id)` | 1-to-1 active workflow state for the project |
| `student_id` | `UUID` | `NOT NULL` | `FK -> students(id)` | Denormalized owner reference for fast student history queries |
| `status` | `VARCHAR(32)` | `NOT NULL` | `'DRAFT'` | FSM state (`DRAFT`, `AI_GENERATED`, `PENDING_REVIEW`, `REVISION_REQUESTED`, `APPROVED`, `PUBLISHED`, `REJECTED`, `UNPUBLISHED`) |
| `revision_number` | `INTEGER` | `NOT NULL` | `1` | Increments each time moderator requests revision |
| `privacy_risk_level` | `VARCHAR(16)` | `NOT NULL` | `'LOW'` | `'LOW'`, `'MEDIUM'`, or `'HIGH'` |
| `quality_score` | `INTEGER` | `NOT NULL` | `0` | Deterministic rubric score (`0..100`) |
| `quality_breakdown` | `JSONB` | `NOT NULL` | `'{}'::jsonb` | Sub-scores (`problem`, `technical`, `insights`, `visuals`, `privacy`) |
| `improvement_recommendations` | `JSONB` | `NOT NULL` | `'[]'::jsonb` | Array of coaching strings |
| `latest_feedback` | `TEXT` | `NULL` | — | Pinned moderator feedback for `REVISION_REQUESTED` or `REJECTED` |
| `submitted_at` | `TIMESTAMPTZ` | `NULL` | — | Timestamp of latest transition into `PENDING_REVIEW` |
| `reviewed_at` | `TIMESTAMPTZ` | `NULL` | — | Timestamp of latest admin moderation decision |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Last update timestamp |

- **Primary Key:** `pk_project_submissions (id)`
- **Foreign Keys:**
  - `fk_submissions_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE`
  - `fk_submissions_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE RESTRICT`
- **Constraints:**
  - `uq_submissions_project UNIQUE (project_id)`
  - `chk_submissions_status CHECK (status IN ('DRAFT', 'AI_GENERATED', 'PENDING_REVIEW', 'REVISION_REQUESTED', 'APPROVED', 'PUBLISHED', 'REJECTED', 'UNPUBLISHED'))`
  - `chk_submissions_risk CHECK (privacy_risk_level IN ('LOW', 'MEDIUM', 'HIGH'))`
  - `chk_submissions_quality CHECK (quality_score BETWEEN 0 AND 100)`
  - `chk_submissions_revision_pos CHECK (revision_number >= 1)`
- **Indexes:**
  - `idx_submissions_mod_queue ON project_submissions (status, privacy_risk_level, submitted_at ASC)` *(optimizes Admin Moderation Queue)*
  - `idx_submissions_student_history ON project_submissions (student_id, updated_at DESC)` *(optimizes Student Submission History)*

---

### 3.5 `generated_contents`
Stores the Simulated AI title options, selected title, 4-part showcase case study, social caption, and SHA-256 content hash used to verify consent integrity.

| Column | Data Type | Nullable | Default / Key | Description |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `UUID` | `NOT NULL` | `PK`, `gen_random_uuid()` | Primary key |
| `submission_id` | `UUID` | `NOT NULL` | `UNIQUE`, `FK -> project_submissions(id)` | Owning submission |
| `title_candidates` | `JSONB` | `NOT NULL` | `'[]'::jsonb` | Array of 3 simulated AI title strings |
| `selected_title` | `VARCHAR(255)` | `NOT NULL` | — | Active title chosen or customized by student |
| `executive_summary` | `TEXT` | `NOT NULL` | — | Section 1: Concise project abstract |
| `challenge_section` | `TEXT` | `NOT NULL` | — | Section 2: Business challenge & context |
| `solution_section` | `TEXT` | `NOT NULL` | — | Section 3: Technical architecture & tools applied |
| `insights_section` | `TEXT` | `NOT NULL` | — | Section 4: Key analytical insights & takeaways |
| `social_caption` | `TEXT` | `NOT NULL` | — | Ready-to-copy LinkedIn / Facebook post text |
| `content_hash` | `VARCHAR(64)` | `NOT NULL` | — | Hex SHA-256 digest of title + sections + screenshot filenames |
| `engine_version` | `VARCHAR(32)` | `NOT NULL` | `'sim-rule-v1'` | Simulator rule version identifier |
| `is_student_edited` | `BOOLEAN` | `NOT NULL` | `FALSE` | `TRUE` once student customizes or masks text |
| `generated_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Initial AI simulation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Latest edit/mask timestamp |

- **Primary Key:** `pk_generated_contents (id)`
- **Foreign Keys:** `fk_gencontent_submission FOREIGN KEY (submission_id) REFERENCES project_submissions(id) ON DELETE CASCADE`
- **Constraints:** `uq_gencontent_submission UNIQUE (submission_id)`
- **Indexes:** `idx_gencontent_title_lower ON generated_contents (LOWER(selected_title))`

---

### 3.6 `privacy_findings`
Individual PII and corporate confidentiality detections flagged on a submission, tracking exact location, severity, suggested mask token, and resolution status.

| Column | Data Type | Nullable | Default / Key | Description |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `UUID` | `NOT NULL` | `PK`, `gen_random_uuid()` | Primary key |
| `submission_id` | `UUID` | `NOT NULL` | `FK -> project_submissions(id)` | Owning submission |
| `field_name` | `VARCHAR(64)` | `NOT NULL` | — | Target field (`selected_title`, `challenge_section`, `insights_section`, etc.) |
| `rule_code` | `VARCHAR(32)` | `NOT NULL` | — | `PII_EMAIL`, `PII_PHONE`, `PII_ID`, `CORP_NAME`, `CORP_FINANCE`, `CORP_SECRET` |
| `severity` | `VARCHAR(16)` | `NOT NULL` | — | `'CRITICAL'` (blocks submit) or `'WARNING'` (requires review) |
| `matched_excerpt` | `VARCHAR(255)` | `NOT NULL` | — | Detected raw span (synthetic data only) |
| `replacement_token` | `VARCHAR(120)` | `NOT NULL` | — | Suggested placeholder (e.g., `[Email cá nhân đã ẩn]`) |
| `char_start` | `INTEGER` | `NOT NULL` | `0` | Start character offset in `field_name` |
| `char_end` | `INTEGER` | `NOT NULL` | `0` | End character offset in `field_name` |
| `resolution_status` | `VARCHAR(20)` | `NOT NULL` | `'OPEN'` | `'OPEN'`, `'MASKED'`, or `'REMOVED'` |
| `resolved_at` | `TIMESTAMPTZ` | `NULL` | — | Timestamp when masked or cleared |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Detection timestamp |

- **Primary Key:** `pk_privacy_findings (id)`
- **Foreign Keys:** `fk_findings_submission FOREIGN KEY (submission_id) REFERENCES project_submissions(id) ON DELETE CASCADE`
- **Constraints:**
  - `chk_findings_rule CHECK (rule_code IN ('PII_EMAIL', 'PII_PHONE', 'PII_ID', 'CORP_NAME', 'CORP_FINANCE', 'CORP_SECRET'))`
  - `chk_findings_severity CHECK (severity IN ('CRITICAL', 'WARNING'))`
  - `chk_findings_resolution CHECK (resolution_status IN ('OPEN', 'MASKED', 'REMOVED'))`
- **Indexes:**
  - `idx_findings_submission_open ON privacy_findings (submission_id, severity, resolution_status)`

---

### 3.7 `student_consents`
Versioned, auditable publishing & IP consent receipts signed by the owning student after reviewing AI-generated and sanitized content.

| Column | Data Type | Nullable | Default / Key | Description |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `UUID` | `NOT NULL` | `PK`, `gen_random_uuid()` | Primary key |
| `submission_id` | `UUID` | `NOT NULL` | `FK -> project_submissions(id)` | Consented submission |
| `student_id` | `UUID` | `NOT NULL` | `FK -> students(id)` | Signing student |
| `consent_version` | `INTEGER` | `NOT NULL` | `1` | Monotonically increasing version per submission (`1, 2, ...`) |
| `confirmed_ip_ownership` | `BOOLEAN` | `NOT NULL` | — | Must be `TRUE` (student owns IP, grants revocable display license) |
| `confirmed_data_sanitized` | `BOOLEAN` | `NOT NULL` | — | Must be `TRUE` (no confidential company or personal data remains) |
| `confirmed_publish_approval` | `BOOLEAN` | `NOT NULL` | — | Must be `TRUE` (approves exact previewed draft & visuals) |
| `approved_attribution_mode` | `VARCHAR(32)` | `NOT NULL` | — | `'FULL_PROFILE'` or `'ANONYMIZED_ORG'` at signing time |
| `approved_content_hash` | `VARCHAR(64)` | `NOT NULL` | — | Exact `content_hash` approved by student |
| `is_active` | `BOOLEAN` | `NOT NULL` | `TRUE` | `FALSE` when superseded by new revision or withdrawn |
| `withdrawn_at` | `TIMESTAMPTZ` | `NULL` | — | Populated if student revokes consent |
| `withdrawal_reason` | `TEXT` | `NULL` | — | Optional student revocation note |
| `consented_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Signing timestamp |

- **Primary Key:** `pk_student_consents (id)`
- **Foreign Keys:**
  - `fk_consents_submission FOREIGN KEY (submission_id) REFERENCES project_submissions(id) ON DELETE RESTRICT`
  - `fk_consents_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE RESTRICT`
- **Constraints:**
  - `uq_consents_submission_ver UNIQUE (submission_id, consent_version)`
  - `chk_consents_all_true CHECK (confirmed_ip_ownership = TRUE AND confirmed_data_sanitized = TRUE AND confirmed_publish_approval = TRUE)`
  - `chk_consents_ver_pos CHECK (consent_version >= 1)`
- **Indexes:**
  - `uq_consents_one_active_per_sub UNIQUE INDEX ON student_consents (submission_id) WHERE is_active = TRUE` *(partial unique index guaranteeing at most one active consent per submission)*

---

### 3.8 `admin_moderations`
Immutable, append-only audit log capturing every submission state change and moderation decision across the lifecycle.

| Column | Data Type | Nullable | Default / Key | Description |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `UUID` | `NOT NULL` | `PK`, `gen_random_uuid()` | Primary key |
| `submission_id` | `UUID` | `NOT NULL` | `FK -> project_submissions(id)` | Audited submission |
| `actor_persona_key` | `VARCHAR(64)` | `NOT NULL` | — | Persona key (`admin-mod-01`, `student-open-01`, etc.) |
| `actor_name` | `VARCHAR(120)` | `NOT NULL` | — | Snapshot of actor display name |
| `actor_role` | `VARCHAR(20)` | `NOT NULL` | — | `'STUDENT'`, `'ADMIN'`, or `'SYSTEM'` |
| `action` | `VARCHAR(32)` | `NOT NULL` | — | `CREATE_DRAFT`, `RUN_AI`, `SUBMIT_CONSENT`, `WITHDRAW_TO_DRAFT`, `APPROVE`, `REQUEST_REVISION`, `REJECT`, `PUBLISH`, `UNPUBLISH`, `RESTORE_APPROVED`, `TOGGLE_HIGHLIGHT` |
| `from_status` | `VARCHAR(32)` | `NULL` | — | Previous state (`NULL` on initial creation) |
| `to_status` | `VARCHAR(32)` | `NOT NULL` | — | Resulting state |
| `reason_category` | `VARCHAR(64)` | `NULL` | — | Structured reason code for revision/rejection/takedown |
| `note` | `TEXT` | `NULL` | — | Reviewer feedback, internal note, or takedown explanation |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Event timestamp |

- **Primary Key:** `pk_admin_moderations (id)`
- **Foreign Keys:** `fk_moderations_submission FOREIGN KEY (submission_id) REFERENCES project_submissions(id) ON DELETE RESTRICT`
- **Constraints:**
  - `chk_moderations_role CHECK (actor_role IN ('STUDENT', 'ADMIN', 'SYSTEM'))`
  - `chk_moderations_action CHECK (action IN ('CREATE_DRAFT', 'RUN_AI', 'SUBMIT_CONSENT', 'WITHDRAW_TO_DRAFT', 'APPROVE', 'REQUEST_REVISION', 'REJECT', 'PUBLISH', 'UNPUBLISH', 'RESTORE_APPROVED', 'TOGGLE_HIGHLIGHT'))`
- **Indexes:**
  - `idx_moderations_sub_time ON admin_moderations (submission_id, created_at ASC)`
  - `idx_moderations_global_time ON admin_moderations (created_at DESC)`

---

### 3.9 `publication_records`
Authoritative public gallery visibility and highlight curation table, linking the published project directly to its authorizing student consent and admin approval event.

| Column | Data Type | Nullable | Default / Key | Description |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `UUID` | `NOT NULL` | `PK`, `gen_random_uuid()` | Primary key |
| `submission_id` | `UUID` | `NOT NULL` | `UNIQUE`, `FK -> project_submissions(id)` | Published submission |
| `project_id` | `UUID` | `NOT NULL` | `UNIQUE`, `FK -> projects(id)` | Published project |
| `consent_id` | `UUID` | `NOT NULL` | `FK -> student_consents(id)` | Mandatory authorizing student consent |
| `approval_moderation_id` | `UUID` | `NOT NULL` | `FK -> admin_moderations(id)` | Mandatory authorizing admin `APPROVE` audit row |
| `public_slug` | `VARCHAR(180)` | `NOT NULL` | `UNIQUE` | Public showcase URL slug (`/showcase/{public_slug}`) |
| `is_active` | `BOOLEAN` | `NOT NULL` | `TRUE` | `TRUE` while `PUBLISHED`; `FALSE` if `UNPUBLISHED` |
| `is_highlighted` | `BOOLEAN` | `NOT NULL` | `FALSE` | Featured in Project Highlights hero strip |
| `badge_code` | `VARCHAR(64)` | `NOT NULL` | — | Awarded course Digital Showcase Badge identifier |
| `published_by` | `VARCHAR(120)` | `NOT NULL` | — | Admin moderator name who published the item |
| `published_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Publication timestamp |
| `unpublished_at` | `TIMESTAMPTZ` | `NULL` | — | Populated on takedown or consent withdrawal |
| `unpublish_reason` | `TEXT` | `NULL` | — | Takedown or withdrawal explanation |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | `NOW()` | Last metadata update timestamp |

- **Primary Key:** `pk_publication_records (id)`
- **Foreign Keys:**
  - `fk_pub_submission FOREIGN KEY (submission_id) REFERENCES project_submissions(id) ON DELETE RESTRICT`
  - `fk_pub_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE RESTRICT`
  - `fk_pub_consent FOREIGN KEY (consent_id) REFERENCES student_consents(id) ON DELETE RESTRICT`
  - `fk_pub_approval FOREIGN KEY (approval_moderation_id) REFERENCES admin_moderations(id) ON DELETE RESTRICT`
- **Constraints:**
  - `uq_pub_submission UNIQUE (submission_id)`
  - `uq_pub_project UNIQUE (project_id)`
  - `uq_pub_slug UNIQUE (public_slug)`
- **Indexes:**
  - `idx_pub_active_gallery ON publication_records (is_active, is_highlighted DESC, published_at DESC) WHERE is_active = TRUE` *(partial index powering `< 20 ms` Public Showcase gallery queries)*

---

## 4. Reference PostgreSQL / Neon DDL

```sql
CREATE TABLE courses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(32) NOT NULL UNIQUE,
    name VARCHAR(120) NOT NULL,
    category_slug VARCHAR(64) NOT NULL UNIQUE,
    description TEXT,
    badge_code VARCHAR(64) NOT NULL,
    badge_name VARCHAR(120) NOT NULL,
    display_order INTEGER NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE students (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    persona_key VARCHAR(64) NOT NULL UNIQUE,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    cohort_type VARCHAR(20) NOT NULL CHECK (cohort_type IN ('OPEN', 'CORPORATE')),
    cohort_code VARCHAR(32) NOT NULL,
    job_title VARCHAR(120),
    company_label VARCHAR(160),
    showcase_points INTEGER NOT NULL DEFAULT 0 CHECK (showcase_points >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID NOT NULL REFERENCES students(id) ON DELETE RESTRICT,
    course_id UUID NOT NULL REFERENCES courses(id) ON DELETE RESTRICT,
    slug VARCHAR(180) NOT NULL UNIQUE,
    industry_domain VARCHAR(80) NOT NULL,
    tools_tags JSONB NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(tools_tags) = 'array'),
    data_origin VARCHAR(32) NOT NULL DEFAULT 'SYNTHETIC_PUBLIC'
        CHECK (data_origin IN ('SYNTHETIC_PUBLIC', 'ANONYMIZED_WORKPLACE')),
    attribution_mode VARCHAR(32) NOT NULL DEFAULT 'FULL_PROFILE'
        CHECK (attribution_mode IN ('FULL_PROFILE', 'ANONYMIZED_ORG')),
    raw_problem_note TEXT NOT NULL DEFAULT '',
    raw_approach_note TEXT NOT NULL DEFAULT '',
    raw_insights_note TEXT NOT NULL DEFAULT '',
    screenshots JSONB NOT NULL DEFAULT '[]'::jsonb
        CHECK (jsonb_typeof(screenshots) = 'array' AND jsonb_array_length(screenshots) <= 3),
    reward_granted BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE project_submissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL UNIQUE REFERENCES projects(id) ON DELETE CASCADE,
    student_id UUID NOT NULL REFERENCES students(id) ON DELETE RESTRICT,
    status VARCHAR(32) NOT NULL DEFAULT 'DRAFT'
        CHECK (status IN ('DRAFT', 'AI_GENERATED', 'PENDING_REVIEW', 'REVISION_REQUESTED',
                          'APPROVED', 'PUBLISHED', 'REJECTED', 'UNPUBLISHED')),
    revision_number INTEGER NOT NULL DEFAULT 1 CHECK (revision_number >= 1),
    privacy_risk_level VARCHAR(16) NOT NULL DEFAULT 'LOW'
        CHECK (privacy_risk_level IN ('LOW', 'MEDIUM', 'HIGH')),
    quality_score INTEGER NOT NULL DEFAULT 0 CHECK (quality_score BETWEEN 0 AND 100),
    quality_breakdown JSONB NOT NULL DEFAULT '{}'::jsonb,
    improvement_recommendations JSONB NOT NULL DEFAULT '[]'::jsonb,
    latest_feedback TEXT,
    submitted_at TIMESTAMPTZ,
    reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE generated_contents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    submission_id UUID NOT NULL UNIQUE REFERENCES project_submissions(id) ON DELETE CASCADE,
    title_candidates JSONB NOT NULL DEFAULT '[]'::jsonb,
    selected_title VARCHAR(255) NOT NULL,
    executive_summary TEXT NOT NULL,
    challenge_section TEXT NOT NULL,
    solution_section TEXT NOT NULL,
    insights_section TEXT NOT NULL,
    social_caption TEXT NOT NULL,
    content_hash VARCHAR(64) NOT NULL,
    engine_version VARCHAR(32) NOT NULL DEFAULT 'sim-rule-v1',
    is_student_edited BOOLEAN NOT NULL DEFAULT FALSE,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE privacy_findings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    submission_id UUID NOT NULL REFERENCES project_submissions(id) ON DELETE CASCADE,
    field_name VARCHAR(64) NOT NULL,
    rule_code VARCHAR(32) NOT NULL
        CHECK (rule_code IN ('PII_EMAIL', 'PII_PHONE', 'PII_ID', 'CORP_NAME', 'CORP_FINANCE', 'CORP_SECRET')),
    severity VARCHAR(16) NOT NULL CHECK (severity IN ('CRITICAL', 'WARNING')),
    matched_excerpt VARCHAR(255) NOT NULL,
    replacement_token VARCHAR(120) NOT NULL,
    char_start INTEGER NOT NULL DEFAULT 0,
    char_end INTEGER NOT NULL DEFAULT 0,
    resolution_status VARCHAR(20) NOT NULL DEFAULT 'OPEN'
        CHECK (resolution_status IN ('OPEN', 'MASKED', 'REMOVED')),
    resolved_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE student_consents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    submission_id UUID NOT NULL REFERENCES project_submissions(id) ON DELETE RESTRICT,
    student_id UUID NOT NULL REFERENCES students(id) ON DELETE RESTRICT,
    consent_version INTEGER NOT NULL CHECK (consent_version >= 1),
    confirmed_ip_ownership BOOLEAN NOT NULL CHECK (confirmed_ip_ownership = TRUE),
    confirmed_data_sanitized BOOLEAN NOT NULL CHECK (confirmed_data_sanitized = TRUE),
    confirmed_publish_approval BOOLEAN NOT NULL CHECK (confirmed_publish_approval = TRUE),
    approved_attribution_mode VARCHAR(32) NOT NULL,
    approved_content_hash VARCHAR(64) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    withdrawn_at TIMESTAMPTZ,
    withdrawal_reason TEXT,
    consented_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (submission_id, consent_version)
);

CREATE TABLE admin_moderations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    submission_id UUID NOT NULL REFERENCES project_submissions(id) ON DELETE RESTRICT,
    actor_persona_key VARCHAR(64) NOT NULL,
    actor_name VARCHAR(120) NOT NULL,
    actor_role VARCHAR(20) NOT NULL CHECK (actor_role IN ('STUDENT', 'ADMIN', 'SYSTEM')),
    action VARCHAR(32) NOT NULL
        CHECK (action IN ('CREATE_DRAFT', 'RUN_AI', 'SUBMIT_CONSENT', 'WITHDRAW_TO_DRAFT',
                          'APPROVE', 'REQUEST_REVISION', 'REJECT', 'PUBLISH',
                          'UNPUBLISH', 'RESTORE_APPROVED', 'TOGGLE_HIGHLIGHT')),
    from_status VARCHAR(32),
    to_status VARCHAR(32) NOT NULL,
    reason_category VARCHAR(64),
    note TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE publication_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    submission_id UUID NOT NULL UNIQUE REFERENCES project_submissions(id) ON DELETE RESTRICT,
    project_id UUID NOT NULL UNIQUE REFERENCES projects(id) ON DELETE RESTRICT,
    consent_id UUID NOT NULL REFERENCES student_consents(id) ON DELETE RESTRICT,
    approval_moderation_id UUID NOT NULL REFERENCES admin_moderations(id) ON DELETE RESTRICT,
    public_slug VARCHAR(180) NOT NULL UNIQUE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_highlighted BOOLEAN NOT NULL DEFAULT FALSE,
    badge_code VARCHAR(64) NOT NULL,
    published_by VARCHAR(120) NOT NULL,
    published_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    unpublished_at TIMESTAMPTZ,
    unpublish_reason TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Performance & Uniqueness Indexes
CREATE INDEX idx_courses_active_order ON courses (is_active, display_order);
CREATE INDEX idx_projects_student ON projects (student_id, updated_at DESC);
CREATE INDEX idx_projects_course_domain ON projects (course_id, industry_domain);
CREATE INDEX idx_projects_tools_tags_gin ON projects USING GIN (tools_tags);
CREATE INDEX idx_submissions_mod_queue ON project_submissions (status, privacy_risk_level, submitted_at ASC);
CREATE INDEX idx_submissions_student_history ON project_submissions (student_id, updated_at DESC);
CREATE INDEX idx_findings_submission_open ON privacy_findings (submission_id, severity, resolution_status);
CREATE UNIQUE INDEX uq_consents_one_active_per_sub ON student_consents (submission_id) WHERE is_active = TRUE;
CREATE INDEX idx_moderations_sub_time ON admin_moderations (submission_id, created_at ASC);
CREATE INDEX idx_moderations_global_time ON admin_moderations (created_at DESC);
CREATE INDEX idx_pub_active_gallery ON publication_records (is_active, is_highlighted DESC, published_at DESC)
    WHERE is_active = TRUE;
```
