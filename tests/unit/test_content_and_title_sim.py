"""Unit tests for deterministic content generation, title generation, and simulation metadata."""

from __future__ import annotations

import re

import pytest

from app.core.enums import CohortType, CourseCode, DataOrigin
from app.simulator import SimulatedAIEngine, SimulationInput, generate_content, generate_titles


def _sample_input(course_code: CourseCode | str) -> SimulationInput:
    return SimulationInput(
        course_code=course_code,
        industry_domain="Retail & E-Commerce",
        tools_tags=("Power BI", "DAX", "Star Schema"),
        cohort_type=CohortType.OPEN,
        data_origin=DataOrigin.SYNTHETIC_PUBLIC,
        raw_problem_note="Theo dõi doanh thu và tồn kho cửa hàng bán lẻ thay thế quy trình tổng hợp Excel thủ công.",
        raw_approach_note="Chuẩn hóa dữ liệu bằng Power Query, thiết kế mô hình Star Schema và hàm DAX Time Intelligence.",
        raw_insights_note="Phát hiện nhóm hàng FMCG tồn kho cao ở khu vực miền Trung giúp đội vận hành điều phối nhập hàng.",
        screenshot_count=1,
        has_redacted_screenshot=True,
    )


@pytest.mark.parametrize(
    "course_code,expected_keyword",
    [
        (CourseCode.POWER_BI, "Power BI"),
        (CourseCode.FABRIC, "Microsoft Fabric"),
        (CourseCode.AI_COPILOT, "AI & Copilot"),
        (CourseCode.DATA_ANALYTICS, "Data Analytics"),
        ("GENERAL_CUSTOM", "Data Project"),
    ],
)
def test_content_and_title_generation_supports_all_tracks_and_general(
    course_code: CourseCode | str, expected_keyword: str
) -> None:
    sim_input = _sample_input(course_code)
    titles = generate_titles(sim_input)
    draft = generate_content(sim_input)

    assert len(titles) == 3
    assert len(set(titles)) == 3
    assert any(expected_keyword in t for t in titles)
    assert draft.selected_title == titles[0]
    assert draft.executive_summary
    assert "Power Query" in draft.solution_section
    assert "FMCG" in draft.insights_section
    assert "#Datapot" in draft.social_caption


def test_simulation_is_100_percent_deterministic_and_includes_required_metadata() -> None:
    engine = SimulatedAIEngine()
    sim_input = _sample_input(CourseCode.POWER_BI)

    first = engine.run_full_simulation(sim_input)
    second = engine.run_full_simulation(sim_input)

    assert first == second
    assert first.simulation_metadata.to_dict() == {
        "simulation": True,
        "engine": "rule-based",
        "version": "1.0",
    }


def test_content_generator_does_not_hallucinate_unstated_numbers() -> None:
    sim_input = _sample_input(CourseCode.FABRIC)
    draft = generate_content(sim_input)

    combined = " ".join(
        [
            draft.selected_title,
            draft.executive_summary,
            draft.challenge_section,
            draft.solution_section,
            draft.insights_section,
            draft.social_caption,
        ]
    )
    # Input contains zero digits, so generated content must contain zero invented numbers
    assert re.findall(r"\d+", combined) == []
