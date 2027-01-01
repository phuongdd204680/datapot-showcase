"""ORM model for `projects` table."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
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


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint(
            "data_origin IN ('SYNTHETIC_PUBLIC', 'ANONYMIZED_WORKPLACE')",
            name="projects_data_origin",
        ),
        CheckConstraint(
            "attribution_mode IN ('FULL_PROFILE', 'ANONYMIZED_ORG')",
            name="projects_attribution",
        ),
        Index("idx_projects_student", "student_id", "updated_at"),
        Index("idx_projects_course_domain", "course_id", "industry_domain"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("students.id", ondelete="RESTRICT"),
        nullable=False,
    )
    course_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("courses.id", ondelete="RESTRICT"),
        nullable=False,
    )
    slug: Mapped[str] = mapped_column(String(180), nullable=False, unique=True)
    industry_domain: Mapped[str] = mapped_column(String(80), nullable=False)
    tools_tags: Mapped[list[str]] = mapped_column(JSON_TYPE, nullable=False, default=list)
    data_origin: Mapped[str] = mapped_column(
        String(32), nullable=False, default="SYNTHETIC_PUBLIC"
    )
    attribution_mode: Mapped[str] = mapped_column(
        String(32), nullable=False, default="FULL_PROFILE"
    )
    raw_problem_note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    raw_approach_note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    raw_insights_note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    screenshots: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON_TYPE, nullable=False, default=list
    )
    reward_granted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow
    )

    student: Mapped[Student] = relationship("Student", back_populates="projects")
    course: Mapped[Course] = relationship("Course", back_populates="projects")
    submission: Mapped[ProjectSubmission | None] = relationship(
        "ProjectSubmission",
        back_populates="project",
        uselist=False,
        cascade="all, delete-orphan",
    )
    publication_record: Mapped[PublicationRecord | None] = relationship(
        "PublicationRecord",
        back_populates="project",
        uselist=False,
    )


from app.models.course import Course  # noqa: E402, F401
from app.models.publication_record import PublicationRecord  # noqa: E402, F401
from app.models.student import Student  # noqa: E402, F401
from app.models.submission import ProjectSubmission  # noqa: E402, F401
