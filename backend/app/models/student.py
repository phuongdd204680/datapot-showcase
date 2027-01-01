"""ORM model for `students` table."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import CheckConstraint, DateTime, Index, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Student(Base):
    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint("cohort_type IN ('OPEN', 'CORPORATE')", name="students_cohort_type"),
        CheckConstraint("showcase_points >= 0", name="students_points_nonneg"),
        Index("idx_students_cohort_type", "cohort_type"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    persona_key: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    cohort_type: Mapped[str] = mapped_column(String(20), nullable=False)
    cohort_code: Mapped[str] = mapped_column(String(32), nullable=False)
    job_title: Mapped[str | None] = mapped_column(String(120), nullable=True)
    company_label: Mapped[str | None] = mapped_column(String(160), nullable=True)
    showcase_points: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow
    )

    projects: Mapped[list[Project]] = relationship("Project", back_populates="student")
    submissions: Mapped[list[ProjectSubmission]] = relationship(
        "ProjectSubmission", back_populates="student"
    )
    consents: Mapped[list[StudentConsent]] = relationship(
        "StudentConsent", back_populates="student"
    )


from app.models.project import Project  # noqa: E402, F401
from app.models.student_consent import StudentConsent  # noqa: E402, F401
from app.models.submission import ProjectSubmission  # noqa: E402, F401
