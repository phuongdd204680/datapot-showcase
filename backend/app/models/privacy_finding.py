"""ORM model for `privacy_findings` table."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class PrivacyFinding(Base):
    __tablename__ = "privacy_findings"
    __table_args__ = (
        CheckConstraint(
            "rule_code IN ('PII_EMAIL', 'PII_PHONE', 'PII_ID', 'CORP_NAME', "
            "'CORP_FINANCE', 'CORP_SECRET')",
            name="findings_rule",
        ),
        CheckConstraint("severity IN ('CRITICAL', 'WARNING')", name="findings_severity"),
        CheckConstraint(
            "resolution_status IN ('OPEN', 'MASKED', 'REMOVED')",
            name="findings_resolution",
        ),
        Index(
            "idx_findings_submission_open",
            "submission_id",
            "severity",
            "resolution_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    submission_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("project_submissions.id", ondelete="CASCADE"),
        nullable=False,
    )
    field_name: Mapped[str] = mapped_column(String(64), nullable=False)
    rule_code: Mapped[str] = mapped_column(String(32), nullable=False)
    severity: Mapped[str] = mapped_column(String(16), nullable=False)
    matched_excerpt: Mapped[str] = mapped_column(String(255), nullable=False)
    replacement_token: Mapped[str] = mapped_column(String(120), nullable=False)
    char_start: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    char_end: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    resolution_status: Mapped[str] = mapped_column(String(20), nullable=False, default="OPEN")
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )

    submission: Mapped[ProjectSubmission] = relationship(
        "ProjectSubmission", back_populates="privacy_findings"
    )


from app.models.submission import ProjectSubmission  # noqa: E402, F401
