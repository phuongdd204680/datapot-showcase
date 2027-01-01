"""Deterministic 3-angle title generator for student showcase projects."""

from __future__ import annotations

import re

from app.simulator.templates import get_course_template, get_industry_vi_label
from app.simulator.types import SimulationInput


def _extract_focus_phrase(raw_problem_note: str, fallback_domain_vi: str) -> str:
    """Extract a clean, concise topic phrase from the first sentence of the problem note."""
    cleaned = re.sub(r"\s+", " ", raw_problem_note).strip()
    if not cleaned:
        return f"Phân tích Dữ liệu ngành {fallback_domain_vi}"

    first_clause = re.split(r"[.!?\n;]", cleaned, maxsplit=1)[0].strip()
    words = first_clause.split()
    if len(words) > 9:
        first_clause = " ".join(words[:9])
    first_clause = first_clause.rstrip(",:;- ")
    if not first_clause:
        return f"Phân tích Dữ liệu ngành {fallback_domain_vi}"
    return first_clause[0].upper() + first_clause[1:]


def generate_titles(sim_input: SimulationInput) -> tuple[str, str, str]:
    """Generate 3 distinct, deterministic title candidates from structured student input."""
    template = get_course_template(sim_input.course_code)
    domain_vi = get_industry_vi_label(sim_input.industry_domain)
    tags = [tag.strip() for tag in sim_input.tools_tags if tag.strip()]
    primary_stack = " & ".join(tags[:2]) if tags else template.short_label
    focus_phrase = _extract_focus_phrase(sim_input.raw_problem_note, domain_vi)

    # 1. Outcome / Domain angle
    outcome_title = (
        f"Tối ưu {focus_phrase} trong lĩnh vực {domain_vi} với {template.short_label}"
    )

    # 2. Technical / Architecture angle
    technical_title = (
        f"Ứng dụng {primary_stack} trong Giải pháp {template.short_label} ngành {domain_vi}"
    )

    # 3. Learner Journey angle
    journey_title = (
        f"Từ Bài toán Thực tế đến Giải pháp {template.short_label}: "
        f"Case Study ngành {domain_vi}"
    )

    return (
        outcome_title[:250].strip(),
        technical_title[:250].strip(),
        journey_title[:250].strip(),
    )
