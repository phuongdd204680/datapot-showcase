"""Deterministic regex & dictionary privacy scanner for PII and corporate confidentiality."""

from __future__ import annotations

import re
from collections.abc import Iterable

from app.core.enums import (
    CohortType,
    DataOrigin,
    PrivacyRiskLevel,
    PrivacyRuleCode,
    PrivacySeverity,
)
from app.simulator.templates import SEEDED_DEMO_COMPANIES
from app.simulator.types import PrivacyFindingCandidate, PrivacyScanResult

# Compiled regex rules ordered by specificity
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")

_PHONE_RE = re.compile(
    r"(?<!\w)(?:\+?84|0)(?:3|5|7|8|9)(?:[\s.\-]?\d){8}\b"
)

# API keys, bearer tokens, password-like strings, DB connection strings, internal domains
_SECRET_RE = re.compile(
    r"(?:"
    r"\bsk-[A-Za-z0-9_\-]{12,}\b"
    r"|\bghp_[A-Za-z0-9]{20,}\b"
    r"|\bAKIA[0-9A-Z]{16}\b"
    r"|\bAIza[0-9A-Za-z\-_]{20,}\b"
    r"|\bBearer\s+[A-Za-z0-9\-._~+/]+=*"
    r"|\b(?:api[\s_\-]?key|access[\s_\-]?token|auth[\s_\-]?token|secret[\s_\-]?key|client[\s_\-]?secret)\s*[:=]\s*['\"]?[A-Za-z0-9\-._~+/=]{6,}['\"]?"
    r"|\b(?:password|passwd|pwd|mat[_\-]?khau|mật\s+khẩu)\s*[:=]\s*['\"]?[^\s,;'\"]{4,}['\"]?"
    r"|\b(?:jdbc:[a-z0-9:\/@.\-_=?&]+|postgresql(?:\+psycopg)?://[^\s,;]+|Server=[^\s;]+(?:;[^\s;]+)*)"
    r"|\b(?:https?://)?[a-z0-9\-]+\.(?:internal|local|corp)(?:/[^\s,;]*)?\b"
    r")",
    re.IGNORECASE,
)

# Personal / Tax / Employee / Customer sensitive IDs & customer name markers
_PII_ID_RE = re.compile(
    r"(?:"
    r"\b(?:CCCD|CMND|MST|CIF|STK)\s*[:#\-]?\s*\d{8,14}\b"
    r"|\b(?:EMP|KH|CUS|CUST|ACC)[\-_]\d{3,10}\b"
    r"|\b(?:Mã\s*KH|Mã\s*khách\s*hàng|Số\s*tài\s*khoản)\s*[:#\-]?\s*[A-Za-z0-9\-]{4,16}\b"
    r"|\b(?:Khách\s+hàng|KH)\s*:\s*[A-ZÀ-Ỹ][a-zà-ỹ]+(?:\s+[A-ZÀ-Ỹ][a-zà-ỹ]+){1,3}\b"
    r")",
    re.IGNORECASE,
)

# Generic Vietnamese & English corporate name patterns
_CORP_GENERIC_RE = re.compile(
    r"(?:"
    r"\b(?:Công\s+ty\s+(?:TNHH|CP|Cổ\s+phần)|CTCP|Tập\s+đoàn)\s+[A-ZÀ-Ỹ][A-Za-zÀ-ỹ0-9&\-]*(?:\s+[A-ZÀ-Ỹ][A-Za-zÀ-ỹ0-9&\-]*){0,4}"
    r"|\b[A-ZÀ-Ỹ][A-Za-zÀ-ỹ0-9&\-]+(?:\s+[A-ZÀ-Ỹ][A-Za-zÀ-ỹ0-9&\-]+){0,3}\s+(?:JSC|Corp\.?|Corporation|Ltd\.?|Co\.,?\s*Ltd)\b"
    r")"
)

# Seeded demo company names (sorted longest-first so full names match before short forms)
_SEEDED_CORP_PATTERN = "|".join(
    re.escape(name) for name in sorted(SEEDED_DEMO_COMPANIES, key=len, reverse=True)
)
_SEEDED_CORP_RE = re.compile(rf"(?<!\w)(?:{_SEEDED_CORP_PATTERN})(?!\w)", re.IGNORECASE)

# Exact currency / financial metric patterns
_FINANCE_RE = re.compile(
    r"(?:"
    r"\b\d{1,3}(?:[.,]\d{1,3})*\s*(?:tỷ|tỉ|triệu|nghìn|ngàn)\s*(?:VNĐ|VND|đồng|USD)?\b"
    r"|\b\d{1,3}(?:[.,]\d{3})+\s*(?:VNĐ|VND|đồng|USD)\b"
    r"|\$\s*\d{1,3}(?:,\d{3})*(?:\.\d{1,2})?(?:\s*[KMBkmb])?\b"
    r")",
    re.IGNORECASE,
)

_REPLACEMENT_TOKENS: dict[PrivacyRuleCode, str] = {
    PrivacyRuleCode.PII_EMAIL: "[Email cá nhân đã ẩn]",
    PrivacyRuleCode.PII_PHONE: "[SĐT đã ẩn]",
    PrivacyRuleCode.PII_ID: "[Thông tin định danh đã ẩn]",
    PrivacyRuleCode.CORP_NAME: "[Doanh nghiệp cùng ngành]",
    PrivacyRuleCode.CORP_FINANCE: "[Số liệu kinh doanh đã chuẩn hóa]",
    PrivacyRuleCode.CORP_SECRET: "[Thông tin bí mật nội bộ đã gỡ]",
}


def _resolve_severity(
    rule_code: PrivacyRuleCode,
    cohort_type: CohortType,
    data_origin: DataOrigin,
) -> PrivacySeverity:
    if rule_code in {
        PrivacyRuleCode.PII_EMAIL,
        PrivacyRuleCode.PII_PHONE,
        PrivacyRuleCode.PII_ID,
        PrivacyRuleCode.CORP_SECRET,
    }:
        return PrivacySeverity.CRITICAL

    if rule_code == PrivacyRuleCode.CORP_NAME:
        if cohort_type == CohortType.CORPORATE or data_origin == DataOrigin.ANONYMIZED_WORKPLACE:
            return PrivacySeverity.CRITICAL
        return PrivacySeverity.WARNING

    if rule_code == PrivacyRuleCode.CORP_FINANCE:
        if cohort_type == CohortType.CORPORATE or data_origin == DataOrigin.ANONYMIZED_WORKPLACE:
            return PrivacySeverity.CRITICAL
        return PrivacySeverity.WARNING

    return PrivacySeverity.WARNING


def _scan_single_field(
    field_name: str,
    text: str,
    cohort_type: CohortType,
    data_origin: DataOrigin,
) -> list[PrivacyFindingCandidate]:
    if not text:
        return []

    raw_matches: list[tuple[int, int, PrivacyRuleCode, str]] = []
    rule_patterns: list[tuple[PrivacyRuleCode, re.Pattern[str]]] = [
        (PrivacyRuleCode.CORP_SECRET, _SECRET_RE),
        (PrivacyRuleCode.PII_EMAIL, _EMAIL_RE),
        (PrivacyRuleCode.PII_PHONE, _PHONE_RE),
        (PrivacyRuleCode.PII_ID, _PII_ID_RE),
        (PrivacyRuleCode.CORP_NAME, _CORP_GENERIC_RE),
        (PrivacyRuleCode.CORP_NAME, _SEEDED_CORP_RE),
        (PrivacyRuleCode.CORP_FINANCE, _FINANCE_RE),
    ]

    for rule_code, pattern in rule_patterns:
        for match in pattern.finditer(text):
            excerpt = match.group(0).strip()
            if not excerpt:
                continue
            start = match.start()
            end = match.start() + len(excerpt)
            raw_matches.append((start, end, rule_code, excerpt))

    # Deduplicate overlapping spans: prefer earliest start, then longest span
    raw_matches.sort(key=lambda item: (item[0], -(item[1] - item[0])))
    accepted: list[PrivacyFindingCandidate] = []
    occupied_end = -1

    for start, end, rule_code, excerpt in raw_matches:
        if start < occupied_end:
            continue
        occupied_end = end
        accepted.append(
            PrivacyFindingCandidate(
                field_name=field_name,
                rule_code=rule_code,
                severity=_resolve_severity(rule_code, cohort_type, data_origin),
                matched_excerpt=excerpt[:255],
                replacement_token=_REPLACEMENT_TOKENS[rule_code],
                char_start=start,
                char_end=end,
            )
        )

    return accepted


def compute_privacy_risk(
    findings: Iterable[PrivacyFindingCandidate],
    cohort_type: CohortType,
) -> tuple[PrivacyRiskLevel, int, int]:
    """Compute aggregate risk level and open CRITICAL/WARNING counts."""
    critical_count = 0
    warning_count = 0
    for item in findings:
        if item.severity == PrivacySeverity.CRITICAL:
            critical_count += 1
        else:
            warning_count += 1

    if critical_count > 0:
        risk = PrivacyRiskLevel.HIGH
    elif warning_count > 0 or cohort_type == CohortType.CORPORATE:
        risk = PrivacyRiskLevel.MEDIUM
    else:
        risk = PrivacyRiskLevel.LOW

    return risk, critical_count, warning_count


def scan_sections(
    fields: dict[str, str],
    *,
    cohort_type: CohortType,
    data_origin: DataOrigin,
) -> PrivacyScanResult:
    """Scan all text fields deterministically and return findings + risk level."""
    all_findings: list[PrivacyFindingCandidate] = []
    for field_name, content in fields.items():
        all_findings.extend(
            _scan_single_field(field_name, content, cohort_type, data_origin)
        )

    risk, critical_count, warning_count = compute_privacy_risk(all_findings, cohort_type)
    return PrivacyScanResult(
        privacy_risk_level=risk,
        open_critical_count=critical_count,
        open_warning_count=warning_count,
        can_submit_consent=(critical_count == 0),
        findings=tuple(all_findings),
    )
