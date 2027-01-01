"""Unit tests for deterministic Data Masker ensuring original content is preserved separately."""

from __future__ import annotations

from app.core.enums import CohortType, DataOrigin, PrivacyRiskLevel
from app.simulator import mask_sections, scan_sections


def test_mask_sections_masks_all_sensitive_spans_and_preserves_original() -> None:
    original_fields = {
        "challenge_section": "Theo dõi 12 cửa hàng của Công ty TNHH Sao Việt, liên hệ nam.tran@saoviet.vn.",
        "insights_section": "Tổng doanh thu quý đạt 48.5 tỷ VNĐ, liên hệ 0912345678, password=Secret1234.",
    }
    snapshot_before = dict(original_fields)

    scan_before = scan_sections(
        original_fields,
        cohort_type=CohortType.CORPORATE,
        data_origin=DataOrigin.ANONYMIZED_WORKPLACE,
    )
    assert scan_before.open_critical_count >= 4

    masked = mask_sections(original_fields, scan_before.findings)

    # Original input dictionary must never be mutated in-place
    assert original_fields == snapshot_before
    assert masked.original_fields == snapshot_before
    assert masked.masked_count == len(scan_before.findings)

    # Sensitive values are removed from masked copy
    assert "nam.tran@saoviet.vn" not in masked.masked_fields["challenge_section"]
    assert "Công ty TNHH Sao Việt" not in masked.masked_fields["challenge_section"]
    assert "48.5 tỷ VNĐ" not in masked.masked_fields["insights_section"]
    assert "0912345678" not in masked.masked_fields["insights_section"]
    assert "Secret1234" not in masked.masked_fields["insights_section"]

    # Re-scanning masked copy clears all CRITICAL findings
    scan_after = scan_sections(
        masked.masked_fields,
        cohort_type=CohortType.CORPORATE,
        data_origin=DataOrigin.ANONYMIZED_WORKPLACE,
    )
    assert scan_after.open_critical_count == 0
    assert scan_after.can_submit_consent is True
    assert scan_after.privacy_risk_level == PrivacyRiskLevel.MEDIUM
