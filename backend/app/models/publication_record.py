"""ORM model for `publication_records` table."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class PublicationRecord(Base):
    __tablename__ = "publication_records"
    __table_args__ = (
        Index(
            "idx_pub_active_gallery",
            "is_active",
            "is_highlighted",
            "published_at",
            postgresql_where=text("is_active = TRUE"),
            sqlite_where=text("is_active = 1"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    submission_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("project_submissions.id", ondelete="RESTRICT"),
        nullable=False,
        unique=True,
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="RESTRICT"),
        nullable=False,
        unique=True,
    )
    consent_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("student_consents.id", ondelete="RESTRICT"),
        nullable=False,
    )
    approval_moderation_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("admin_moderations.id", ondelete="RESTRICT"),
        nullable=False,
    )
    public_slug: Mapped[str] = mapped_column(String(180), nullable=False, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_highlighted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    badge_code: Mapped[str] = mapped_column(String(64), nullable=False)
    published_by: Mapped[str] = mapped_column(String(120), nullable=False)
    published_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )
    unpublished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    unpublish_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow
    )

    submission: Mapped[ProjectSubmission] = relationship(
        "ProjectSubmission", back_populates="publication_record"
    )
    project: Mapped[Project] = relationship("Project", back_populates="publication_record")
    consent: Mapped[StudentConsent] = relationship("StudentConsent", back_populates="publications")
    approval_moderation: Mapped[AdminModeration] = relationship("AdminModeration")


from app.models.admin_moderation import AdminModeration  # noqa: E402, F401
from app.models.project import Project  # noqa: E402, F401
from app.models.student_consent import StudentConsent  # noqa: E402, F401
from app.models.submission import ProjectSubmission  # noqa: E402, F401
