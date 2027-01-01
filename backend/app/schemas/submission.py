"""Pydantic v2 DTO schemas for Submission content editing, consent, withdrawal, and detail."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import (
    AttributionMode,
    CohortType,
    CourseCode,
    DataOrigin,
    SubmissionStatus,
)
from app.schemas.project import ScreenshotDTO
from app.schemas.simulator import (
    GeneratedContentDTO,
    PrivacyReportDTO,
    QualityEvaluationDTO,
    SimulationMetadataDTO,
)


class ContentUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    selected_title: str | None = Field(default=None, min_length=10, max_length=255)
    executive_summary: str | None = Field(default=None, min_length=20, max_length=4000)
    challenge_section: str | None = Field(default=None, min_length=20, max_length=4000)
    solution_section: str | None = Field(default=None, min_length=20, max_length=4000)
    insights_section: str | None = Field(default=None, min_length=20, max_length=4000)
    social_caption: str | None = Field(default=None, min_length=20, max_length=4000)


class ConsentSubmitRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    confirmed_ip_ownership: bool
    confirmed_data_sanitized: bool
    confirmed_publish_approval: bool
    approved_attribution_mode: AttributionMode
    approved_content_hash: str = Field(min_length=64, max_length=64)


class ConsentReceiptDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    consent_id: uuid.UUID
    consent_version: int
    approved_attribution_mode: AttributionMode
    approved_content_hash: str
    is_active: bool
    consented_at: datetime
    withdrawn_at: datetime | None = None
    withdrawal_reason: str | None = None


class ConsentSubmitResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    status: SubmissionStatus
    consent_receipt: ConsentReceiptDTO


class WithdrawRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    reason: str | None = Field(default=None, max_length=1000)


class WithdrawResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    status: SubmissionStatus


class ModerationAuditEventDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: uuid.UUID
    actor_persona_key: str
    actor_name: str
    actor_role: str
    action: str
    from_status: str | None = None
    to_status: str
    reason_category: str | None = None
    note: str | None = None
    created_at: datetime


class PublicationSummaryDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    publication_id: uuid.UUID
    public_slug: str
    is_active: bool
    is_highlighted: bool
    badge_code: str
    published_by: str
    published_at: datetime
    unpublished_at: datetime | None = None
    unpublish_reason: str | None = None


class SubmissionFullDetailResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: uuid.UUID
    submission_id: uuid.UUID
    slug: str
    course_code: CourseCode
    course_name: str
    student_id: uuid.UUID
    student_name: str
    cohort_type: CohortType
    cohort_code: str
    industry_domain: str
    tools_tags: list[str]
    data_origin: DataOrigin
    attribution_mode: AttributionMode
    raw_problem_note: str
    raw_approach_note: str
    raw_insights_note: str
    screenshots: list[ScreenshotDTO]
    status: SubmissionStatus
    revision_number: int
    latest_feedback: str | None = None
    submitted_at: datetime | None = None
    reviewed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    simulation_metadata: SimulationMetadataDTO | None = None
    generated_content: GeneratedContentDTO | None = None
    privacy_report: PrivacyReportDTO | None = None
    quality_evaluation: QualityEvaluationDTO | None = None
    active_consent: ConsentReceiptDTO | None = None
    consent_history: list[ConsentReceiptDTO] = []
    moderation_history: list[ModerationAuditEventDTO] = []
    publication: PublicationSummaryDTO | None = None
