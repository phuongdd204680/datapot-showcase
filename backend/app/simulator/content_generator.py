"""Deterministic, grounded 4-section case study & social caption generator."""

from __future__ import annotations

import re

from app.simulator.templates import get_course_template, get_industry_vi_label
from app.simulator.title_generator import generate_titles
from app.simulator.types import GeneratedDraft, SimulationInput


def _normalize_note(text: str) -> str:
    """Normalize bullet lists and whitespace into clean prose without inventing numbers."""
    raw_lines = [line.strip() for line in text.splitlines() if line.strip()]
    normalized_parts: list[str] = []
    for line in raw_lines:
        stripped = re.sub(r"^(?:[-*•]+|\d+[.)])\s+", "", line).strip()
        if not stripped:
            continue
        if stripped[-1] not in ".!?;":
            stripped = f"{stripped}."
        normalized_parts.append(stripped)

    cleaned = re.sub(r"\s+", " ", " ".join(normalized_parts)).strip()
    if not cleaned:
        return ""
    if cleaned[-1] not in ".!?":
        cleaned = f"{cleaned}."
    return cleaned


def _format_tags_phrase(tags: tuple[str, ...], fallback: str) -> str:
    clean_tags = [tag.strip() for tag in tags if tag.strip()]
    if not clean_tags:
        return fallback
    if len(clean_tags) == 1:
        return clean_tags[0]
    if len(clean_tags) == 2:
        return f"{clean_tags[0]} và {clean_tags[1]}"
    return f"{', '.join(clean_tags[:-1])} và {clean_tags[-1]}"


def generate_content(sim_input: SimulationInput) -> GeneratedDraft:
    """Compose a grounded 4-part showcase case study and social caption offline."""
    template = get_course_template(sim_input.course_code)
    domain_vi = get_industry_vi_label(sim_input.industry_domain)
    tags_phrase = _format_tags_phrase(sim_input.tools_tags, template.short_label)

    problem = _normalize_note(sim_input.raw_problem_note)
    approach = _normalize_note(sim_input.raw_approach_note)
    insights = _normalize_note(sim_input.raw_insights_note)

    titles = generate_titles(sim_input)
    selected_title = titles[0]

    executive_summary = (
        f"Dự án thực hành thuộc lộ trình {template.display_name} tại Datapot, "
        f"ứng dụng {tags_phrase} để {template.focus_phrase} trong lĩnh vực {domain_vi}."
    )

    challenge_section = (
        f"Bối cảnh & bài toán ({domain_vi}): {problem}"
        if problem
        else f"Bối cảnh & bài toán ({domain_vi}): Cần chuẩn hóa dữ liệu và theo dõi hiệu quả vận hành."
    )

    solution_section = (
        f"Giải pháp kỹ thuật ({template.architecture_framing} với {tags_phrase}): {approach}"
        if approach
        else f"Giải pháp kỹ thuật: Áp dụng {tags_phrase} để chuẩn hóa luồng xử lý và trực quan hóa dữ liệu."
    )

    insights_section = (
        f"Giá trị mang lại & phát hiện chính: {insights}"
        if insights
        else "Giá trị mang lại & phát hiện chính: Hỗ trợ theo dõi chỉ số vận hành rõ ràng và minh bạch hơn."
    )

    hashtags = " ".join(template.hashtags)
    social_caption = (
        f"Mình vừa hoàn thành dự án thực hành khóa {template.display_name} tại Datapot! "
        f"Với bài toán thuộc lĩnh vực {domain_vi}, mình đã áp dụng {tags_phrase} để {template.focus_phrase}. "
        f"Điểm tâm đắc nhất sau dự án là cách tổ chức dữ liệu bài bản và trình bày góc nhìn phục vụ quyết định thực tế. "
        f"{hashtags}"
    )

    return GeneratedDraft(
        title_candidates=titles,
        selected_title=selected_title,
        executive_summary=executive_summary,
        challenge_section=challenge_section,
        solution_section=solution_section,
        insights_section=insights_section,
        social_caption=social_caption,
    )
