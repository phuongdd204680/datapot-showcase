"""Pydantic v2 DTO schemas for Student and Admin dashboard statistics."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.core.enums import CohortType, CourseCode


class EarnedBadgeDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    badge_code: str
    badge_name: str
    earned_at: datetime


class StudentStatsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    student_name: str
    cohort_type: CohortType
    total_submissions: int
    action_required_count: int
    published_count: int
    showcase_points: int
    next_reward_tier_points: int
    earned_badges: list[EarnedBadgeDTO]


class AdminOverviewKPIsDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pending_review_count: int
    approved_ready_count: int
    revision_requested_count: int
    published_count: int
    high_privacy_risk_open_count: int


class CoursePublishedCountDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    course_code: CourseCode
    course_name: str
    published_count: int


class GovernanceMetricsDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    approval_rate_percent: float
    average_published_quality_score: float
    total_sensitive_findings_masked: int


class AdminStatsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    overview_kpis: AdminOverviewKPIsDTO
    funnel_by_status: dict[str, int]
    published_by_course: list[CoursePublishedCountDTO]
    governance_metrics: GovernanceMetricsDTO
