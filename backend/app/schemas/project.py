"""Pydantic v2 DTO schemas for Project creation, editing, and screenshot management."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.enums import (
    AttributionMode,
    CohortType,
    CourseCode,
    DataOrigin,
    PrivacyRiskLevel,
    SubmissionStatus,
)


class ScreenshotDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    filename: str
    url: str
    is_redacted: bool = False
    caption: str = ""


class ProjectCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    course_code: CourseCode
    industry_domain: str = Field(min_length=2, max_length=80)
    tools_tags: list[str] = Field(min_length=1, max_length=6)
    data_origin: DataOrigin = DataOrigin.SYNTHETIC_PUBLIC
    attribution_mode: AttributionMode | None = None
    raw_problem_note: str = Field(default="", max_length=4000)
    raw_approach_note: str = Field(default="", max_length=4000)
    raw_insights_note: str = Field(default="", max_length=4000)

    @field_validator("tools_tags")
    @classmethod
    def validate_tags(cls, value: list[str]) -> list[str]:
        cleaned = [item.strip() for item in value if item.strip()]
        if not cleaned or len(cleaned) > 6:
            raise ValueError("tools_tags must contain between 1 and 6 non-empty tags.")
        for tag in cleaned:
            if len(tag) < 2 or len(tag) > 40:
                raise ValueError("Each tag in tools_tags must be 2..40 characters.")
        return cleaned


class ProjectUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    course_code: CourseCode | None = None
    industry_domain: str | None = Field(default=None, min_length=2, max_length=80)
    tools_tags: list[str] | None = Field(default=None, min_length=1, max_length=6)
    data_origin: DataOrigin | None = None
    attribution_mode: AttributionMode | None = None
    raw_problem_note: str | None = Field(default=None, max_length=4000)
    raw_approach_note: str | None = Field(default=None, max_length=4000)
    raw_insights_note: str | None = Field(default=None, max_length=4000)

    @field_validator("tools_tags")
    @classmethod
    def validate_tags(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        cleaned = [item.strip() for item in value if item.strip()]
        if not cleaned or len(cleaned) > 6:
            raise ValueError("tools_tags must contain between 1 and 6 non-empty tags.")
        for tag in cleaned:
            if len(tag) < 2 or len(tag) > 40:
                raise ValueError("Each tag in tools_tags must be 2..40 characters.")
        return cleaned


class ProjectCreateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: uuid.UUID
    submission_id: uuid.UUID
    slug: str
    course_code: CourseCode
    cohort_type: CohortType
    attribution_mode: AttributionMode
    status: SubmissionStatus
    screenshots: list[ScreenshotDTO]
    created_at: datetime


class ProjectSummaryItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: uuid.UUID
    submission_id: uuid.UUID
    slug: str
    course_code: CourseCode
    course_name: str
    industry_domain: str
    tools_tags: list[str]
    selected_title: str | None = None
    status: SubmissionStatus
    privacy_risk_level: PrivacyRiskLevel
    quality_score: int
    revision_number: int
    latest_feedback: str | None = None
    public_slug: str | None = None
    updated_at: datetime


class MyProjectsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total: int
    items: list[ProjectSummaryItem]


class ImageUploadResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    image: ScreenshotDTO
    total_screenshots: int


class ImageDeleteResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    deleted_image_id: str
    total_screenshots: int
