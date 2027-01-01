"""Pure Python dataclasses for the offline Simulated AI Engine."""

from __future__ import annotations

from dataclasses import dataclass, field

from app.core.enums import (
    CohortType,
    CourseCode,
    DataOrigin,
    PrivacyRiskLevel,
    PrivacyRuleCode,
    PrivacySeverity,
    QualityBand,
)


@dataclass(frozen=True)
class SimulationMetadata:
    simulation: bool = True
    engine: str = "rule-based"
    version: str = "1.0"

    def to_dict(self) -> dict[str, bool | str]:
        return {
            "simulation": self.simulation,
            "engine": self.engine,
            "version": self.version,
        }


@dataclass(frozen=True)
class SimulationInput:
    course_code: CourseCode | str
    industry_domain: str
    tools_tags: tuple[str, ...]
    cohort_type: CohortType
    data_origin: DataOrigin
    raw_problem_note: str
    raw_approach_note: str
    raw_insights_note: str
    screenshot_count: int = 0
    has_redacted_screenshot: bool = False


@dataclass(frozen=True)
class GeneratedDraft:
    title_candidates: tuple[str, ...]
    selected_title: str
    executive_summary: str
    challenge_section: str
    solution_section: str
    insights_section: str
    social_caption: str

    def as_scannable_fields(self) -> dict[str, str]:
        return {
            "selected_title": self.selected_title,
            "executive_summary": self.executive_summary,
            "challenge_section": self.challenge_section,
            "solution_section": self.solution_section,
            "insights_section": self.insights_section,
            "social_caption": self.social_caption,
        }


@dataclass(frozen=True)
class PrivacyFindingCandidate:
    field_name: str
    rule_code: PrivacyRuleCode
    severity: PrivacySeverity
    matched_excerpt: str
    replacement_token: str
    char_start: int
    char_end: int


@dataclass(frozen=True)
class PrivacyScanResult:
    privacy_risk_level: PrivacyRiskLevel
    open_critical_count: int
    open_warning_count: int
    can_submit_consent: bool
    findings: tuple[PrivacyFindingCandidate, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class MaskingResult:
    original_fields: dict[str, str]
    masked_fields: dict[str, str]
    masked_count: int
    applied_rules: tuple[str, ...]


@dataclass(frozen=True)
class QualityCriterionDetail:
    key: str
    label: str
    score: int
    max_score: int
    explanation: str


@dataclass(frozen=True)
class QualityEvaluation:
    quality_score: int
    quality_band: QualityBand
    quality_breakdown: dict[str, int]
    criteria_details: tuple[QualityCriterionDetail, ...]
    improvement_recommendations: tuple[str, ...]


@dataclass(frozen=True)
class SimulationResult:
    simulation_metadata: SimulationMetadata
    generated_draft: GeneratedDraft
    privacy_scan: PrivacyScanResult
    quality_evaluation: QualityEvaluation
