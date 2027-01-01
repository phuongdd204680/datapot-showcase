"""Initial 9-table Neon-compatible PostgreSQL schema for Datapot Showcase.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-31 00:00:00+00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0001_initial_schema"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "courses",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("code", sa.String(32), nullable=False, unique=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("category_slug", sa.String(64), nullable=False, unique=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("badge_code", sa.String(64), nullable=False),
        sa.Column("badge_name", sa.String(120), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("TRUE")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
    )

    op.create_table(
        "students",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("persona_key", sa.String(64), nullable=False, unique=True),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("cohort_type", sa.String(20), nullable=False),
        sa.Column("cohort_code", sa.String(32), nullable=False),
        sa.Column("job_title", sa.String(120), nullable=True),
        sa.Column("company_label", sa.String(160), nullable=True),
        sa.Column("showcase_points", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.CheckConstraint("cohort_type IN ('OPEN', 'CORPORATE')", name="cohort_type"),
        sa.CheckConstraint("showcase_points >= 0", name="points_nonneg"),
    )

    op.create_table(
        "projects",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "student_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("students.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "course_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("courses.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("slug", sa.String(180), nullable=False, unique=True),
        sa.Column("industry_domain", sa.String(80), nullable=False),
        sa.Column(
            "tools_tags",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "data_origin",
            sa.String(32),
            nullable=False,
            server_default=sa.text("'SYNTHETIC_PUBLIC'"),
        ),
        sa.Column(
            "attribution_mode",
            sa.String(32),
            nullable=False,
            server_default=sa.text("'FULL_PROFILE'"),
        ),
        sa.Column("raw_problem_note", sa.Text(), nullable=False, server_default=sa.text("''")),
        sa.Column("raw_approach_note", sa.Text(), nullable=False, server_default=sa.text("''")),
        sa.Column("raw_insights_note", sa.Text(), nullable=False, server_default=sa.text("''")),
        sa.Column(
            "screenshots",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column("reward_granted", sa.Boolean(), nullable=False, server_default=sa.text("FALSE")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.CheckConstraint(
            "data_origin IN ('SYNTHETIC_PUBLIC', 'ANONYMIZED_WORKPLACE')",
            name="data_origin",
        ),
        sa.CheckConstraint(
            "attribution_mode IN ('FULL_PROFILE', 'ANONYMIZED_ORG')",
            name="attribution",
        ),
        sa.CheckConstraint(
            "jsonb_typeof(tools_tags) = 'array'",
            name="tags_array",
        ),
        sa.CheckConstraint(
            "jsonb_typeof(screenshots) = 'array' AND jsonb_array_length(screenshots) <= 3",
            name="screenshots_max",
        ),
    )

    op.create_table(
        "project_submissions",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column(
            "student_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("students.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("status", sa.String(32), nullable=False, server_default=sa.text("'DRAFT'")),
        sa.Column("revision_number", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column(
            "privacy_risk_level", sa.String(16), nullable=False, server_default=sa.text("'LOW'")
        ),
        sa.Column("quality_score", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column(
            "quality_breakdown",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "improvement_recommendations",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column("latest_feedback", sa.Text(), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.CheckConstraint(
            "status IN ('DRAFT', 'AI_GENERATED', 'PENDING_REVIEW', 'REVISION_REQUESTED', "
            "'APPROVED', 'PUBLISHED', 'REJECTED', 'UNPUBLISHED')",
            name="status",
        ),
        sa.CheckConstraint(
            "privacy_risk_level IN ('LOW', 'MEDIUM', 'HIGH')",
            name="risk",
        ),
        sa.CheckConstraint(
            "quality_score BETWEEN 0 AND 100",
            name="quality",
        ),
        sa.CheckConstraint("revision_number >= 1", name="revision_pos"),
    )

    op.create_table(
        "generated_contents",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "submission_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("project_submissions.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column(
            "title_candidates",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column("selected_title", sa.String(255), nullable=False),
        sa.Column("executive_summary", sa.Text(), nullable=False),
        sa.Column("challenge_section", sa.Text(), nullable=False),
        sa.Column("solution_section", sa.Text(), nullable=False),
        sa.Column("insights_section", sa.Text(), nullable=False),
        sa.Column("social_caption", sa.Text(), nullable=False),
        sa.Column("content_hash", sa.String(64), nullable=False),
        sa.Column(
            "engine_version",
            sa.String(32),
            nullable=False,
            server_default=sa.text("'rule-based-1.0'"),
        ),
        sa.Column(
            "is_student_edited", sa.Boolean(), nullable=False, server_default=sa.text("FALSE")
        ),
        sa.Column(
            "generated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
    )

    op.create_table(
        "privacy_findings",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "submission_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("project_submissions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("field_name", sa.String(64), nullable=False),
        sa.Column("rule_code", sa.String(32), nullable=False),
        sa.Column("severity", sa.String(16), nullable=False),
        sa.Column("matched_excerpt", sa.String(255), nullable=False),
        sa.Column("replacement_token", sa.String(120), nullable=False),
        sa.Column("char_start", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("char_end", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column(
            "resolution_status", sa.String(20), nullable=False, server_default=sa.text("'OPEN'")
        ),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.CheckConstraint(
            "rule_code IN ('PII_EMAIL', 'PII_PHONE', 'PII_ID', 'CORP_NAME', "
            "'CORP_FINANCE', 'CORP_SECRET')",
            name="rule",
        ),
        sa.CheckConstraint("severity IN ('CRITICAL', 'WARNING')", name="severity"),
        sa.CheckConstraint(
            "resolution_status IN ('OPEN', 'MASKED', 'REMOVED')",
            name="resolution",
        ),
    )

    op.create_table(
        "student_consents",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "submission_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("project_submissions.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "student_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("students.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("consent_version", sa.Integer(), nullable=False),
        sa.Column("confirmed_ip_ownership", sa.Boolean(), nullable=False),
        sa.Column("confirmed_data_sanitized", sa.Boolean(), nullable=False),
        sa.Column("confirmed_publish_approval", sa.Boolean(), nullable=False),
        sa.Column("approved_attribution_mode", sa.String(32), nullable=False),
        sa.Column("approved_content_hash", sa.String(64), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("TRUE")),
        sa.Column("withdrawn_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("withdrawal_reason", sa.Text(), nullable=True),
        sa.Column(
            "consented_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.UniqueConstraint("submission_id", "consent_version", name="uq_consents_submission_ver"),
        sa.CheckConstraint(
            "confirmed_ip_ownership = TRUE AND confirmed_data_sanitized = TRUE "
            "AND confirmed_publish_approval = TRUE",
            name="all_true",
        ),
        sa.CheckConstraint("consent_version >= 1", name="ver_pos"),
    )

    op.create_table(
        "admin_moderations",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "submission_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("project_submissions.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("actor_persona_key", sa.String(64), nullable=False),
        sa.Column("actor_name", sa.String(120), nullable=False),
        sa.Column("actor_role", sa.String(20), nullable=False),
        sa.Column("action", sa.String(32), nullable=False),
        sa.Column("from_status", sa.String(32), nullable=True),
        sa.Column("to_status", sa.String(32), nullable=False),
        sa.Column("reason_category", sa.String(64), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.CheckConstraint(
            "actor_role IN ('STUDENT', 'ADMIN', 'SYSTEM')",
            name="role",
        ),
        sa.CheckConstraint(
            "action IN ('CREATE_DRAFT', 'RUN_AI', 'SUBMIT_CONSENT', 'WITHDRAW_TO_DRAFT', "
            "'APPROVE', 'REQUEST_REVISION', 'REJECT', 'PUBLISH', "
            "'UNPUBLISH', 'RESTORE_APPROVED', 'TOGGLE_HIGHLIGHT')",
            name="action",
        ),
    )

    op.create_table(
        "publication_records",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "submission_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("project_submissions.id", ondelete="RESTRICT"),
            nullable=False,
            unique=True,
        ),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="RESTRICT"),
            nullable=False,
            unique=True,
        ),
        sa.Column(
            "consent_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("student_consents.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "approval_moderation_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("admin_moderations.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("public_slug", sa.String(180), nullable=False, unique=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("TRUE")),
        sa.Column("is_highlighted", sa.Boolean(), nullable=False, server_default=sa.text("FALSE")),
        sa.Column("badge_code", sa.String(64), nullable=False),
        sa.Column("published_by", sa.String(120), nullable=False),
        sa.Column(
            "published_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.Column("unpublished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("unpublish_reason", sa.Text(), nullable=True),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
    )

    # Indexes matching docs/DATABASE_DESIGN.md
    op.create_index("idx_courses_active_order", "courses", ["is_active", "display_order"])
    op.create_index("idx_students_cohort_type", "students", ["cohort_type"])
    op.create_index("idx_projects_student", "projects", ["student_id", sa.text("updated_at DESC")])
    op.create_index("idx_projects_course_domain", "projects", ["course_id", "industry_domain"])
    op.create_index(
        "idx_projects_tools_tags_gin",
        "projects",
        ["tools_tags"],
        postgresql_using="gin",
    )
    op.create_index(
        "idx_submissions_mod_queue",
        "project_submissions",
        ["status", "privacy_risk_level", "submitted_at"],
    )
    op.create_index(
        "idx_submissions_student_history",
        "project_submissions",
        ["student_id", sa.text("updated_at DESC")],
    )
    op.create_index(
        "idx_gencontent_title_lower",
        "generated_contents",
        [sa.text("LOWER(selected_title)")],
    )
    op.create_index(
        "idx_findings_submission_open",
        "privacy_findings",
        ["submission_id", "severity", "resolution_status"],
    )
    op.create_index(
        "uq_consents_one_active_per_sub",
        "student_consents",
        ["submission_id"],
        unique=True,
        postgresql_where=sa.text("is_active = TRUE"),
    )
    op.create_index(
        "idx_moderations_sub_time",
        "admin_moderations",
        ["submission_id", "created_at"],
    )
    op.create_index(
        "idx_moderations_global_time",
        "admin_moderations",
        [sa.text("created_at DESC")],
    )
    op.create_index(
        "idx_pub_active_gallery",
        "publication_records",
        ["is_active", sa.text("is_highlighted DESC"), sa.text("published_at DESC")],
        postgresql_where=sa.text("is_active = TRUE"),
    )


def downgrade() -> None:
    op.drop_table("publication_records")
    op.drop_table("admin_moderations")
    op.drop_table("student_consents")
    op.drop_table("privacy_findings")
    op.drop_table("generated_contents")
    op.drop_table("project_submissions")
    op.drop_table("projects")
    op.drop_table("students")
    op.drop_table("courses")
