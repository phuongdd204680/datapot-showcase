"""Pydantic v2 DTO schemas for Admin Moderation, Publication, and Audit History."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import CohortType, CourseCode, PrivacyRiskLevel, SubmissionStatus


class ModerationQueueItemDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    project_id: uuid.UUID
    selected_title: str | None = None
    student_name: str
    cohort_type: CohortType
    cohort_code: str
    course_code: CourseCode
    privacy_risk_level: PrivacyRiskLevel
    quality_score: int
    status: SubmissionStatus
    consent_version: int | None = None
    is_highlighted: bool = False
    submitted_at: datetime | None = None
    updated_at: datetime


class ModerationQueueResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total: int
    items: list[ModerationQueueItemDTO]


class AdminApproveRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    note: str | None = Field(default=None, max_length=2000)


class AdminApproveResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    status: SubmissionStatus
    moderation_event_id: uuid.UUID
    reviewed_at: datetime


class AdminRevisionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    reason_category: str = Field(min_length=2, max_length=64)
    note: str = Field(min_length=10, max_length=2000)


class AdminRevisionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    status: SubmissionStatus
    revision_number: int
    latest_feedback: str


class AdminRejectRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    reason_category: str = Field(min_length=2, max_length=64)
    note: str = Field(min_length=10, max_length=2000)


class AdminRejectResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    status: SubmissionStatus
    latest_feedback: str
    reviewed_at: datetime


class AdminPublishRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    is_highlighted: bool = False
    approve_and_publish: bool = False
    note: str | None = Field(default=None, max_length=2000)


class PublishedRecordDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    publication_id: uuid.UUID
    public_slug: str
    is_highlighted: bool
    badge_code: str
    published_at: datetime


class AdminPublishResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    status: SubmissionStatus
    publication: PublishedRecordDTO
    reward_issued_now: bool
    student_total_points: int


class HighlightToggleRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_highlighted: bool


class HighlightToggleResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    public_slug: str
    is_highlighted: bool


class AdminUnpublishRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    reason_category: str = Field(default="ADMIN_TAKEDOWN", min_length=2, max_length=64)
    note: str = Field(min_length=5, max_length=2000)


class AdminUnpublishResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    status: SubmissionStatus


class AdminRestoreRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    note: str | None = Field(default=None, max_length=2000)


class AdminRestoreResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    status: SubmissionStatus


class GlobalModerationHistoryItemDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: uuid.UUID
    submission_id: uuid.UUID
    project_slug: str
    selected_title: str | None = None
    actor_persona_key: str
    actor_name: str
    actor_role: str
    action: str
    from_status: str | None = None
    to_status: str
    reason_category: str | None = None
    note: str | None = None
    created_at: datetime


class GlobalModerationHistoryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total: int
    items: list[GlobalModerationHistoryItemDTO]
