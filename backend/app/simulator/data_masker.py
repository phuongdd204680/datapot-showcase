"""Context-preserving deterministic data masking preserving original content separately."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from app.simulator.types import MaskingResult, PrivacyFindingCandidate


def mask_sections(
    fields: dict[str, str],
    findings: Iterable[PrivacyFindingCandidate],
) -> MaskingResult:
    """Return masked copy of fields while keeping original_fields completely untouched."""
    original_copy = dict(fields)
    masked_copy = dict(fields)

    findings_by_field: dict[str, list[PrivacyFindingCandidate]] = defaultdict(list)
    applied_rules: list[str] = []

    for finding in findings:
        if finding.field_name in masked_copy:
            findings_by_field[finding.field_name].append(finding)

    masked_count = 0
    for field_name, field_findings in findings_by_field.items():
        text = masked_copy[field_name]
        # Replace from right to left using verified character offsets first
        ordered = sorted(field_findings, key=lambda f: f.char_start, reverse=True)
        for item in ordered:
            if (
                0 <= item.char_start < item.char_end <= len(text)
                and text[item.char_start : item.char_end] == item.matched_excerpt
            ):
                text = text[: item.char_start] + item.replacement_token + text[item.char_end :]
                masked_count += 1
                applied_rules.append(item.rule_code.value)
            elif item.matched_excerpt and item.matched_excerpt in text:
                text = text.replace(item.matched_excerpt, item.replacement_token, 1)
                masked_count += 1
                applied_rules.append(item.rule_code.value)
        masked_copy[field_name] = text

    return MaskingResult(
        original_fields=original_copy,
        masked_fields=masked_copy,
        masked_count=masked_count,
        applied_rules=tuple(dict.fromkeys(applied_rules)),
    )
