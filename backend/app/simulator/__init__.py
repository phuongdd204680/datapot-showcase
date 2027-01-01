"""Independent, 100% deterministic offline Simulated AI Engine for Datapot Showcase."""

from app.simulator.content_generator import generate_content
from app.simulator.data_masker import mask_sections
from app.simulator.engine import SIMULATION_METADATA, SimulatedAIEngine
from app.simulator.privacy_scanner import scan_sections
from app.simulator.quality_scorer import evaluate_quality
from app.simulator.title_generator import generate_titles
from app.simulator.types import (
    GeneratedDraft,
    MaskingResult,
    PrivacyFindingCandidate,
    PrivacyScanResult,
    QualityCriterionDetail,
    QualityEvaluation,
    SimulationInput,
    SimulationMetadata,
    SimulationResult,
)

__all__ = [
    "SIMULATION_METADATA",
    "SimulatedAIEngine",
    "SimulationInput",
    "SimulationMetadata",
    "GeneratedDraft",
    "PrivacyFindingCandidate",
    "PrivacyScanResult",
    "MaskingResult",
    "QualityCriterionDetail",
    "QualityEvaluation",
    "SimulationResult",
    "generate_titles",
    "generate_content",
    "scan_sections",
    "mask_sections",
    "evaluate_quality",
]
