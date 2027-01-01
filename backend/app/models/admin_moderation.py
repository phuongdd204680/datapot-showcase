"""ORM model for `admin_moderations` append-only audit log table."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class AdminModeration(Base):
    __tablename__ = "admin_moderations"
    __table_args__ = (
        CheckConstraint(
            "actor_role IN ('STUDENT', 'ADMIN', 'SYSTEM')",
            name="moderations_role",
        ),
        CheckConstraint(
            "action IN ('CREATE_DRAFT', 'RUN_AI', 'SUBMIT_CONSENT', 'WITHDRAW_TO_DRAFT', "
            "'APPROVE', 'REQUEST_REVISION', 'REJECT', 'PUBLISH', "
            "'UNPUBLISH', 'RESTORE_APPROVED', 'TOGGLE_HIGHLIGHT')",
            name="moderations_action",
        ),
        Index("idx_moderations_sub_time", "submission_id", "created_at"),
        Index("idx_moderations_global_time", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    submission_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("project_submissions.id", ondelete="RESTRICT"),
        nullable=False,
    )
    actor_persona_key: Mapped[str] = mapped_column(String(64), nullable=False)
    actor_name: Mapped[str] = mapped_column(String(120), nullable=False)
    actor_role: Mapped[str] = mapped_column(String(20), nullable=False)
    action: Mapped[str] = mapped_column(String(32), nullable=False)
    from_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    to_status: Mapped[str] = mapped_column(String(32), nullable=False)
    reason_category: Mapped[str | None] = mapped_column(String(64), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )

    submission: Mapped[ProjectSubmission] = relationship(
        "ProjectSubmission", back_populates="moderations"
    )


from app.models.submission import ProjectSubmission  # noqa: E402, F401
