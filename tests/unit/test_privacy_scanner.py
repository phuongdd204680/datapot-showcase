"""Unit tests for deterministic Privacy Scanner covering PII, secrets, companies, and customers."""

from __future__ import annotations

from app.core.enums import (
    CohortType,
    DataOrigin,
    PrivacyRiskLevel,
    PrivacyRuleCode,
    PrivacySeverity,
)
from app.simulator import scan_sections


def test_detects_email_phone_api_keys_passwords_companies_and_customer_info() -> None:
    fields = {
        "challenge_section": (
            "Dự án cho Công ty TNHH Sao Việt và VinaRetail, liên hệ nam.tran@saoviet.vn "
            "hoặc SĐT 0912345678 / +84 987 654 321."
        ),
        "solution_section": (
            "Kết nối API dùng api_key=abc123456789, token sk-proj1234567890abcdef, "
            "password=SuperSecret99 và jdbc:postgresql://db.internal/prod."
        ),
        "insights_section": (
            "Hồ sơ Khách hàng: Nguyễn Văn Hùng (CCCD: 079095001234, Mã KH: KH-88991) "
            "ghi nhận doanh thu 48.5 tỷ VNĐ và $120,000."
        ),
    }

    result = scan_sections(
        fields,
        cohort_type=CohortType.CORPORATE,
        data_origin=DataOrigin.ANONYMIZED_WORKPLACE,
    )

    rules_found = {f.rule_code for f in result.findings}
    assert PrivacyRuleCode.PII_EMAIL in rules_found
    assert PrivacyRuleCode.PII_PHONE in rules_found
    assert PrivacyRuleCode.PII_ID in rules_found
    assert PrivacyRuleCode.CORP_NAME in rules_found
    assert PrivacyRuleCode.CORP_FINANCE in rules_found
    assert PrivacyRuleCode.CORP_SECRET in rules_found

    assert result.privacy_risk_level == PrivacyRiskLevel.HIGH
    assert result.open_critical_count >= 7
    assert result.can_submit_consent is False


def test_company_and_finance_severity_differs_between_open_and_corporate_cohorts() -> None:
    fields = {
        "challenge_section": "Phân tích chuỗi bán lẻ mẫu của An Phát Logistics với doanh thu 15.2 tỷ VNĐ.",
    }

    open_scan = scan_sections(
        fields,
        cohort_type=CohortType.OPEN,
        data_origin=DataOrigin.SYNTHETIC_PUBLIC,
    )
    corp_scan = scan_sections(
        fields,
        cohort_type=CohortType.CORPORATE,
        data_origin=DataOrigin.ANONYMIZED_WORKPLACE,
    )

    assert all(f.severity == PrivacySeverity.WARNING for f in open_scan.findings)
    assert open_scan.privacy_risk_level == PrivacyRiskLevel.MEDIUM
    assert open_scan.can_submit_consent is True

    assert all(f.severity == PrivacySeverity.CRITICAL for f in corp_scan.findings)
    assert corp_scan.privacy_risk_level == PrivacyRiskLevel.HIGH
    assert corp_scan.can_submit_consent is False


def test_clean_open_cohort_text_returns_low_risk() -> None:
    result = scan_sections(
        {
            "challenge_section": "Xây dựng mô hình Star Schema để phân tích tồn kho tổng hợp trên dữ liệu giả lập.",
        },
        cohort_type=CohortType.OPEN,
        data_origin=DataOrigin.SYNTHETIC_PUBLIC,
    )
    assert result.findings == ()
    assert result.privacy_risk_level == PrivacyRiskLevel.LOW
    assert result.can_submit_consent is True
