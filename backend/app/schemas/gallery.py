"""Pydantic v2 DTO schemas for Public Showcase Gallery (zero PII / raw-note leak)."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.core.enums import AttributionMode, CourseCode
from app.schemas.project import ScreenshotDTO


class PublicAuthorDisplayDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: str
    subtitle: str
    attribution_mode: AttributionMode
    badge_code: str
    badge_name: str


class PublicCourseDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: CourseCode
    name: str
    category_slug: str
    description: str | None = None
    badge_code: str
    badge_name: str
    published_count: int


class PublicProjectCardDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    public_slug: str
    title: str
    executive_summary: str
    course_code: CourseCode
    course_name: str
    industry_domain: str
    tools_tags: list[str]
    thumbnail_url: str | None = None
    author_display: PublicAuthorDisplayDTO
    is_highlighted: bool
    published_at: datetime


class PublicGallerySearchResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total: int
    page: int
    page_size: int
    items: list[PublicProjectCardDTO]


class PublicProjectDetailDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    public_slug: str
    title: str
    executive_summary: str
    challenge_section: str
    solution_section: str
    insights_section: str
    social_caption: str
    course_code: CourseCode
    course_name: str
    industry_domain: str
    tools_tags: list[str]
    screenshots: list[ScreenshotDTO]
    author_display: PublicAuthorDisplayDTO
    is_highlighted: bool
    published_at: datetime
