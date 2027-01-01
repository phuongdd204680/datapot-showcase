"""Pydantic v2 DTO schemas for the Offline Simulated AI Engine responses."""

from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import (
    FindingResolutionStatus,
    MaskMode,
    PrivacyRiskLevel,
    PrivacyRuleCode,
    PrivacySeverity,
    QualityBand,
    RegenerateMode,
    SubmissionStatus,
)


class SimulationMetadataDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    simulation: bool = True
    engine: str = "rule-based"
    version: str = "1.0"


class GeneratedContentDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title_candidates: list[str]
    selected_title: str
    executive_summary: str
    challenge_section: str
    solution_section: str
    insights_section: str
    social_caption: str
    content_hash: str
    engine_version: str
    is_student_edited: bool


class PrivacyFindingDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: uuid.UUID
    field_name: str
    rule_code: PrivacyRuleCode
    severity: PrivacySeverity
    matched_excerpt: str
    replacement_token: str
    char_start: int
    char_end: int
    resolution_status: FindingResolutionStatus


class PrivacyReportDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    privacy_risk_level: PrivacyRiskLevel
    open_critical_count: int
    open_warning_count: int
    can_submit_consent: bool
    findings: list[PrivacyFindingDTO]


class QualityCriterionDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str
    label: str
    score: int
    max_score: int
    explanation: str


class QualityEvaluationDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quality_score: int
    quality_band: QualityBand
    quality_breakdown: dict[str, int]
    criteria_details: list[QualityCriterionDTO] = []
    improvement_recommendations: list[str]


class SimulateAIRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    regenerate_mode: RegenerateMode = RegenerateMode.FULL


class SimulateAIResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    status: SubmissionStatus
    engine_version: str
    simulation_metadata: SimulationMetadataDTO
    generated_content: GeneratedContentDTO
    privacy_report: PrivacyReportDTO
    quality_evaluation: QualityEvaluationDTO


class PrivacyScanResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    simulation_metadata: SimulationMetadataDTO
    privacy_report: PrivacyReportDTO
    quality_evaluation: QualityEvaluationDTO


class PrivacyMaskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: MaskMode = MaskMode.ALL
    finding_ids: list[uuid.UUID] = Field(default_factory=list)


class PrivacyMaskResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: uuid.UUID
    masked_count: int
    content_hash: str
    simulation_metadata: SimulationMetadataDTO
    generated_content: GeneratedContentDTO
    privacy_report: PrivacyReportDTO
    quality_evaluation: QualityEvaluationDTO
