"""ORM model for `project_submissions` table."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    Uuid,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

JSON_TYPE = JSON().with_variant(JSONB(), "postgresql")


def _utcnow() -> datetime:
    return datetime.now(UTC)


class ProjectSubmission(Base):
    __tablename__ = "project_submissions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('DRAFT', 'AI_GENERATED', 'PENDING_REVIEW', 'REVISION_REQUESTED', "
            "'APPROVED', 'PUBLISHED', 'REJECTED', 'UNPUBLISHED')",
            name="submissions_status",
        ),
        CheckConstraint(
            "privacy_risk_level IN ('LOW', 'MEDIUM', 'HIGH')",
            name="submissions_risk",
        ),
        CheckConstraint(
            "quality_score >= 0 AND quality_score <= 100",
            name="submissions_quality",
        ),
        CheckConstraint("revision_number >= 1", name="submissions_revision_pos"),
        Index("idx_submissions_mod_queue", "status", "privacy_risk_level", "submitted_at"),
        Index("idx_submissions_student_history", "student_id", "updated_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("students.id", ondelete="RESTRICT"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="DRAFT")
    revision_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    privacy_risk_level: Mapped[str] = mapped_column(String(16), nullable=False, default="LOW")
    quality_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    quality_breakdown: Mapped[dict[str, Any]] = mapped_column(
        JSON_TYPE, nullable=False, default=dict
    )
    improvement_recommendations: Mapped[list[str]] = mapped_column(
        JSON_TYPE, nullable=False, default=list
    )
    latest_feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow
    )

    project: Mapped[Project] = relationship("Project", back_populates="submission")
    student: Mapped[Student] = relationship("Student", back_populates="submissions")
    generated_content: Mapped[GeneratedContent | None] = relationship(
        "GeneratedContent",
        back_populates="submission",
        uselist=False,
        cascade="all, delete-orphan",
    )
    privacy_findings: Mapped[list[PrivacyFinding]] = relationship(
        "PrivacyFinding",
        back_populates="submission",
        cascade="all, delete-orphan",
    )
    consents: Mapped[list[StudentConsent]] = relationship(
        "StudentConsent",
        back_populates="submission",
        order_by="StudentConsent.consent_version",
    )
    moderations: Mapped[list[AdminModeration]] = relationship(
        "AdminModeration",
        back_populates="submission",
        order_by="AdminModeration.created_at",
    )
    publication_record: Mapped[PublicationRecord | None] = relationship(
        "PublicationRecord",
        back_populates="submission",
        uselist=False,
    )


from app.models.admin_moderation import AdminModeration  # noqa: E402, F401
from app.models.generated_content import GeneratedContent  # noqa: E402, F401
from app.models.privacy_finding import PrivacyFinding  # noqa: E402, F401
from app.models.project import Project  # noqa: E402, F401
from app.models.publication_record import PublicationRecord  # noqa: E402, F401
from app.models.student import Student  # noqa: E402, F401
from app.models.student_consent import StudentConsent  # noqa: E402, F401
