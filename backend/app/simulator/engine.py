"""Facade orchestrating the offline deterministic rule-based Simulated AI Engine."""

from __future__ import annotations

from app.core.enums import CohortType, DataOrigin
from app.simulator.content_generator import generate_content
from app.simulator.data_masker import mask_sections
from app.simulator.privacy_scanner import scan_sections
from app.simulator.quality_scorer import evaluate_quality
from app.simulator.title_generator import generate_titles
from app.simulator.types import (
    MaskingResult,
    PrivacyFindingCandidate,
    PrivacyScanResult,
    QualityEvaluation,
    SimulationInput,
    SimulationMetadata,
    SimulationResult,
)

SIMULATION_METADATA = SimulationMetadata(
    simulation=True,
    engine="rule-based",
    version="1.0",
)


class SimulatedAIEngine:
    """100% deterministic, zero-network rule-based showcase assistant."""

    metadata: SimulationMetadata = SIMULATION_METADATA

    def run_full_simulation(self, sim_input: SimulationInput) -> SimulationResult:
        """Generate titles & 4-section draft, scan for sensitive data, and score quality."""
        draft = generate_content(sim_input)
        privacy_scan = scan_sections(
            draft.as_scannable_fields(),
            cohort_type=sim_input.cohort_type,
            data_origin=sim_input.data_origin,
        )
        quality_eval = evaluate_quality(
            selected_title=draft.selected_title,
            executive_summary=draft.executive_summary,
            challenge_section=draft.challenge_section,
            solution_section=draft.solution_section,
            insights_section=draft.insights_section,
            tools_tags=sim_input.tools_tags,
            screenshot_count=sim_input.screenshot_count,
            has_redacted_screenshot=sim_input.has_redacted_screenshot,
            privacy_scan=privacy_scan,
        )
        return SimulationResult(
            simulation_metadata=self.metadata,
            generated_draft=draft,
            privacy_scan=privacy_scan,
            quality_evaluation=quality_eval,
        )

    def regenerate_titles(self, sim_input: SimulationInput) -> tuple[str, str, str]:
        """Generate 3 fresh deterministic titles from structured project input."""
        return generate_titles(sim_input)

    def scan_and_score(
        self,
        *,
        fields: dict[str, str],
        tools_tags: tuple[str, ...] | list[str],
        cohort_type: CohortType,
        data_origin: DataOrigin,
        screenshot_count: int,
        has_redacted_screenshot: bool,
    ) -> tuple[PrivacyScanResult, QualityEvaluation]:
        """Re-scan edited fields for sensitive info and recalculate quality rubric."""
        privacy_scan = scan_sections(
            fields,
            cohort_type=cohort_type,
            data_origin=data_origin,
        )
        quality_eval = evaluate_quality(
            selected_title=fields.get("selected_title", ""),
            executive_summary=fields.get("executive_summary", ""),
            challenge_section=fields.get("challenge_section", ""),
            solution_section=fields.get("solution_section", ""),
            insights_section=fields.get("insights_section", ""),
            tools_tags=tools_tags,
            screenshot_count=screenshot_count,
            has_redacted_screenshot=has_redacted_screenshot,
            privacy_scan=privacy_scan,
        )
        return privacy_scan, quality_eval

    def apply_masking(
        self,
        fields: dict[str, str],
        findings: list[PrivacyFindingCandidate],
    ) -> MaskingResult:
        """Apply deterministic placeholders without mutating original input fields."""
        return mask_sections(fields, findings)
