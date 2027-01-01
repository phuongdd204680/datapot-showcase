"""Canonical SHA-256 content hashing for cryptographic consent integrity."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable


def compute_content_hash(
    *,
    selected_title: str,
    executive_summary: str,
    challenge_section: str,
    solution_section: str,
    insights_section: str,
    social_caption: str,
    screenshot_filenames: Iterable[str],
    attribution_mode: str,
) -> str:
    """Return deterministic 64-char hex SHA-256 digest binding consent to exact content."""
    canonical_payload = {
        "selected_title": selected_title.strip(),
        "executive_summary": executive_summary.strip(),
        "challenge_section": challenge_section.strip(),
        "solution_section": solution_section.strip(),
        "insights_section": insights_section.strip(),
        "social_caption": social_caption.strip(),
        "screenshot_filenames": list(screenshot_filenames),
        "attribution_mode": attribution_mode.strip(),
    }
    serialized = json.dumps(
        canonical_payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()
