"""Canonical domain enumerations shared across ORM models, services, and API schemas."""

from __future__ import annotations

from enum import StrEnum


class UserRole(StrEnum):
    PUBLIC = "PUBLIC"
    STUDENT = "STUDENT"
    ADMIN = "ADMIN"


class CohortType(StrEnum):
    OPEN = "OPEN"
    CORPORATE = "CORPORATE"


class CourseCode(StrEnum):
    POWER_BI = "POWER_BI"
    FABRIC = "FABRIC"
    AI_COPILOT = "AI_COPILOT"
    DATA_ANALYTICS = "DATA_ANALYTICS"


class DataOrigin(StrEnum):
    SYNTHETIC_PUBLIC = "SYNTHETIC_PUBLIC"
    ANONYMIZED_WORKPLACE = "ANONYMIZED_WORKPLACE"


class AttributionMode(StrEnum):
    FULL_PROFILE = "FULL_PROFILE"
    ANONYMIZED_ORG = "ANONYMIZED_ORG"


class SubmissionStatus(StrEnum):
    DRAFT = "DRAFT"
    AI_GENERATED = "AI_GENERATED"
    PENDING_REVIEW = "PENDING_REVIEW"
    REVISION_REQUESTED = "REVISION_REQUESTED"
    APPROVED = "APPROVED"
    PUBLISHED = "PUBLISHED"
    REJECTED = "REJECTED"
    UNPUBLISHED = "UNPUBLISHED"


class PrivacyRiskLevel(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class PrivacyRuleCode(StrEnum):
    PII_EMAIL = "PII_EMAIL"
    PII_PHONE = "PII_PHONE"
    PII_ID = "PII_ID"
    CORP_NAME = "CORP_NAME"
    CORP_FINANCE = "CORP_FINANCE"
    CORP_SECRET = "CORP_SECRET"


class PrivacySeverity(StrEnum):
    CRITICAL = "CRITICAL"
    WARNING = "WARNING"


class FindingResolutionStatus(StrEnum):
    OPEN = "OPEN"
    MASKED = "MASKED"
    REMOVED = "REMOVED"


class ModerationAction(StrEnum):
    CREATE_DRAFT = "CREATE_DRAFT"
    RUN_AI = "RUN_AI"
    SUBMIT_CONSENT = "SUBMIT_CONSENT"
    WITHDRAW_TO_DRAFT = "WITHDRAW_TO_DRAFT"
    APPROVE = "APPROVE"
    REQUEST_REVISION = "REQUEST_REVISION"
    REJECT = "REJECT"
    PUBLISH = "PUBLISH"
    UNPUBLISH = "UNPUBLISH"
    RESTORE_APPROVED = "RESTORE_APPROVED"
    TOGGLE_HIGHLIGHT = "TOGGLE_HIGHLIGHT"


class QualityBand(StrEnum):
    NEEDS_IMPROVEMENT = "NEEDS_IMPROVEMENT"
    GOOD = "GOOD"
    SHOWCASE_READY = "SHOWCASE_READY"


class MaskMode(StrEnum):
    ALL = "ALL"
    SELECTED = "SELECTED"


class RegenerateMode(StrEnum):
    FULL = "FULL"
    TITLES_ONLY = "TITLES_ONLY"
