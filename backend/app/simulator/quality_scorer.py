"""Explainable 0-100 deterministic quality scoring rubric and coaching recommender."""

from __future__ import annotations

import re

from app.core.enums import QualityBand
from app.simulator.types import PrivacyScanResult, QualityCriterionDetail, QualityEvaluation

_OBJECTIVE_KEYWORDS = (
    "mục tiêu",
    "bài toán",
    "giải quyết",
    "theo dõi",
    "tối ưu",
    "tự động",
    "khó khăn",
    "thủ công",
    "quyết định",
    "dashboard",
    "báo cáo",
    "phân tích",
    "problem",
    "goal",
    "objective",
)

_VALUE_KEYWORDS = (
    "phát hiện",
    "giúp",
    "tiết kiệm",
    "cải thiện",
    "giảm",
    "tăng",
    "rút ngắn",
    "tồn kho",
    "doanh thu",
    "hiệu quả",
    "giá trị",
    "quyết định",
    "insight",
    "impact",
    "kết quả",
)


def _count_keyword_hits(text: str, keywords: tuple[str, ...]) -> int:
    lowered = text.lower()
    return sum(1 for kw in keywords if kw in lowered)


def _word_count(text: str) -> int:
    return len(re.findall(r"\S+", text.strip()))


def evaluate_quality(
    *,
    selected_title: str,
    executive_summary: str,
    challenge_section: str,
    solution_section: str,
    insights_section: str,
    tools_tags: tuple[str, ...] | list[str],
    screenshot_count: int,
    has_redacted_screenshot: bool,
    privacy_scan: PrivacyScanResult,
) -> QualityEvaluation:
    """Compute an explainable 0-100 rubric score, criterion rationales, and suggestions."""
    recommendations: list[str] = []

    # 1. Description completeness & objective clarity (0-20)
    challenge_words = _word_count(challenge_section)
    summary_words = _word_count(executive_summary)
    obj_hits = _count_keyword_hits(f"{selected_title} {challenge_section}", _OBJECTIVE_KEYWORDS)
    problem_score = 0
    if challenge_words >= 20:
        problem_score += 12
    elif challenge_words >= 10:
        problem_score += 8
    elif challenge_words > 0:
        problem_score += 4
    if summary_words >= 12:
        problem_score += 4
    elif summary_words > 0:
        problem_score += 2
    problem_score += min(4, obj_hits * 2)
    problem_score = min(20, problem_score)
    if problem_score < 16:
        recommendations.append(
            "Bổ sung bối cảnh bài toán và mục tiêu rõ ràng hơn: giải pháp này phục vụ ai và xử lý khó khăn cụ thể nào?"
        )

    # 2. Technology & tools specificity (0-25)
    clean_tags = [t.strip() for t in tools_tags if t.strip()]
    solution_words = _word_count(solution_section)
    mentioned_tags = sum(
        1 for tag in clean_tags if tag.lower() in solution_section.lower()
    )
    tech_score = 0
    tech_score += min(10, len(clean_tags) * 3)
    if solution_words >= 22:
        tech_score += 10
    elif solution_words >= 12:
        tech_score += 6
    elif solution_words > 0:
        tech_score += 3
    tech_score += min(5, mentioned_tags * 2 + (1 if mentioned_tags > 0 else 0))
    tech_score = min(25, tech_score)
    if tech_score < 20:
        recommendations.append(
            "Nêu rõ thêm kỹ thuật và công cụ cốt lõi đã áp dụng (ví dụ: Star Schema, DAX, Power Query, Medallion Lakehouse, Prompt Engineering)."
        )

    # 3. Business value explanation & insights depth (0-20)
    insights_words = _word_count(insights_section)
    value_hits = _count_keyword_hits(insights_section, _VALUE_KEYWORDS)
    insights_score = 0
    if insights_words >= 18:
        insights_score += 12
    elif insights_words >= 10:
        insights_score += 8
    elif insights_words > 0:
        insights_score += 4
    insights_score += min(8, value_hits * 3)
    insights_score = min(20, insights_score)
    if insights_score < 16:
        recommendations.append(
            "Làm rõ thêm 1-2 phát hiện chính (Key Insights) hoặc giá trị vận hành/quyết định mà dự án hỗ trợ."
        )

    # 4. Visual completeness & content readability (0-20)
    visual_score = 0
    if screenshot_count >= 1:
        visual_score += 13
    if screenshot_count >= 2 or has_redacted_screenshot:
        visual_score += 3
    # Content readability check (all 4 sections populated and non-repetitive title)
    sections_populated = all(
        _word_count(sec) >= 8
        for sec in (executive_summary, challenge_section, solution_section, insights_section)
    )
    if sections_populated and 10 <= len(selected_title.strip()) <= 200:
        visual_score += 4
    elif len(selected_title.strip()) >= 10:
        visual_score += 2
    visual_score = min(20, visual_score)
    if screenshot_count == 0:
        recommendations.append(
            "Tải lên ít nhất 1 ảnh chụp màn hình Dashboard/ứng dụng (đã che thông tin nhạy cảm)."
        )
    elif visual_score < 18:
        recommendations.append(
            "Cân nhắc bổ sung thêm góc nhìn chi tiết hoặc rà soát độ mạch lạc của từng phần nội dung."
        )

    # 5. Privacy & editorial readiness (0-15)
    if privacy_scan.open_critical_count > 0:
        privacy_score = 0
        recommendations.insert(
            0,
            f"Sử dụng tính năng 'Che tự động' để xử lý {privacy_scan.open_critical_count} thông tin nhạy cảm mức nghiêm trọng (CRITICAL) trước khi gửi duyệt.",
        )
    elif privacy_scan.open_warning_count > 0:
        privacy_score = 8
        recommendations.append(
            f"Kiểm tra lại {privacy_scan.open_warning_count} cảnh báo dữ liệu mức WARNING để đảm bảo không lộ thông tin nội bộ."
        )
    else:
        privacy_score = 15

    total_score = problem_score + tech_score + insights_score + visual_score + privacy_score
    total_score = max(0, min(100, total_score))

    if total_score >= 80:
        band = QualityBand.SHOWCASE_READY
    elif total_score >= 60:
        band = QualityBand.GOOD
    else:
        band = QualityBand.NEEDS_IMPROVEMENT

    breakdown = {
        "problem_clarity": problem_score,
        "technical_specificity": tech_score,
        "insights_depth": insights_score,
        "visual_completeness": visual_score,
        "privacy_readiness": privacy_score,
    }

    criteria_details = (
        QualityCriterionDetail(
            key="problem_clarity",
            label="Description Completeness & Objective Clarity",
            score=problem_score,
            max_score=20,
            explanation=f"Executive summary ({summary_words} words) and business challenge ({challenge_words} words) with {obj_hits} objective indicators.",
        ),
        QualityCriterionDetail(
            key="technical_specificity",
            label="Technology & Implementation Specificity",
            score=tech_score,
            max_score=25,
            explanation=f"{len(clean_tags)} tools/skills tagged ({mentioned_tags} referenced directly in the {solution_words}-word solution).",
        ),
        QualityCriterionDetail(
            key="insights_depth",
            label="Business Value & Analytical Insights",
            score=insights_score,
            max_score=20,
            explanation=f"Insights section ({insights_words} words) with {value_hits} business value / outcome signals.",
        ),
        QualityCriterionDetail(
            key="visual_completeness",
            label="Visual Completeness & Content Readability",
            score=visual_score,
            max_score=20,
            explanation=f"{screenshot_count} sanitized screenshot(s) attached; structured 4-section readability {'complete' if sections_populated else 'partial'}.",
        ),
        QualityCriterionDetail(
            key="privacy_readiness",
            label="Privacy & Confidentiality Readiness",
            score=privacy_score,
            max_score=15,
            explanation=f"{privacy_scan.open_critical_count} open CRITICAL and {privacy_scan.open_warning_count} open WARNING findings.",
        ),
    )

    return QualityEvaluation(
        quality_score=total_score,
        quality_band=band,
        quality_breakdown=breakdown,
        criteria_details=criteria_details,
        improvement_recommendations=tuple(recommendations[:4]),
    )
