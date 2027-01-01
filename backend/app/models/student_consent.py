"""ORM model for `student_consents` table."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class StudentConsent(Base):
    __tablename__ = "student_consents"
    __table_args__ = (
        UniqueConstraint("submission_id", "consent_version", name="uq_consents_submission_ver"),
        CheckConstraint(
            "confirmed_ip_ownership = true AND confirmed_data_sanitized = true "
            "AND confirmed_publish_approval = true",
            name="consents_all_true",
        ),
        CheckConstraint("consent_version >= 1", name="consents_ver_pos"),
        Index(
            "uq_consents_one_active_per_sub",
            "submission_id",
            unique=True,
            postgresql_where=text("is_active = TRUE"),
            sqlite_where=text("is_active = 1"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    submission_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("project_submissions.id", ondelete="RESTRICT"),
        nullable=False,
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("students.id", ondelete="RESTRICT"),
        nullable=False,
    )
    consent_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    confirmed_ip_ownership: Mapped[bool] = mapped_column(Boolean, nullable=False)
    confirmed_data_sanitized: Mapped[bool] = mapped_column(Boolean, nullable=False)
    confirmed_publish_approval: Mapped[bool] = mapped_column(Boolean, nullable=False)
    approved_attribution_mode: Mapped[str] = mapped_column(String(32), nullable=False)
    approved_content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    withdrawn_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    withdrawal_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    consented_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )

    submission: Mapped[ProjectSubmission] = relationship(
        "ProjectSubmission", back_populates="consents"
    )
    student: Mapped[Student] = relationship("Student", back_populates="consents")
    publications: Mapped[list[PublicationRecord]] = relationship(
        "PublicationRecord", back_populates="consent"
    )


from app.models.publication_record import PublicationRecord  # noqa: E402, F401
from app.models.student import Student  # noqa: E402, F401
from app.models.submission import ProjectSubmission  # noqa: E402, F401
