"""Repository for ProjectSubmission, StudentConsent, Moderation, and Publication queries."""

from __future__ import annotations

import uuid

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, joinedload

from app.models.admin_moderation import AdminModeration
from app.models.course import Course
from app.models.project import Project
from app.models.publication_record import PublicationRecord
from app.models.student import Student
from app.models.student_consent import StudentConsent
from app.models.submission import ProjectSubmission


class SubmissionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_submission_full(self, submission_id: uuid.UUID) -> ProjectSubmission | None:
        stmt = (
            select(ProjectSubmission)
            .where(ProjectSubmission.id == submission_id)
            .options(
                joinedload(ProjectSubmission.project).joinedload(Project.course),
                joinedload(ProjectSubmission.student),
                joinedload(ProjectSubmission.generated_content),
                joinedload(ProjectSubmission.privacy_findings),
                joinedload(ProjectSubmission.consents),
                joinedload(ProjectSubmission.moderations),
                joinedload(ProjectSubmission.publication_record),
            )
            .execution_options(populate_existing=True)
        )
        return self.db.scalars(stmt).unique().first()

    def get_active_consent(self, submission_id: uuid.UUID) -> StudentConsent | None:
        stmt = select(StudentConsent).where(
            StudentConsent.submission_id == submission_id,
            StudentConsent.is_active.is_(True),
        )
        return self.db.scalar(stmt)

    def get_latest_consent(self, submission_id: uuid.UUID) -> StudentConsent | None:
        stmt = (
            select(StudentConsent)
            .where(StudentConsent.submission_id == submission_id)
            .order_by(StudentConsent.consent_version.desc())
        )
        return self.db.scalars(stmt).first()

    def get_max_consent_version(self, submission_id: uuid.UUID) -> int:
        val = self.db.scalar(
            select(func.max(StudentConsent.consent_version)).where(
                StudentConsent.submission_id == submission_id
            )
        )
        return int(val or 0)

    def get_latest_approval_moderation(self, submission_id: uuid.UUID) -> AdminModeration | None:
        stmt = (
            select(AdminModeration)
            .where(
                AdminModeration.submission_id == submission_id,
                AdminModeration.action == "APPROVE",
            )
            .order_by(AdminModeration.created_at.desc())
        )
        return self.db.scalars(stmt).first()

    def public_slug_exists(
        self, public_slug: str, exclude_submission_id: uuid.UUID | None = None
    ) -> bool:
        stmt = select(PublicationRecord.id).where(PublicationRecord.public_slug == public_slug)
        if exclude_submission_id is not None:
            stmt = stmt.where(PublicationRecord.submission_id != exclude_submission_id)
        return self.db.scalar(stmt) is not None

    def list_moderation_queue(
        self,
        *,
        status_filter: str | None = None,
        course_code: str | None = None,
        cohort_type: str | None = None,
        privacy_risk_level: str | None = None,
        sort: str = "oldest_first",
        limit: int = 100,
    ) -> list[ProjectSubmission]:
        stmt = (
            select(ProjectSubmission)
            .join(Project, ProjectSubmission.project_id == Project.id)
            .join(Course, Project.course_id == Course.id)
            .join(Student, ProjectSubmission.student_id == Student.id)
            .options(
                joinedload(ProjectSubmission.project).joinedload(Project.course),
                joinedload(ProjectSubmission.student),
                joinedload(ProjectSubmission.generated_content),
                joinedload(ProjectSubmission.consents),
                joinedload(ProjectSubmission.publication_record),
            )
        )
        if status_filter:
            stmt = stmt.where(ProjectSubmission.status == status_filter)
        if course_code:
            stmt = stmt.where(Course.code == course_code)
        if cohort_type:
            stmt = stmt.where(Student.cohort_type == cohort_type)
        if privacy_risk_level:
            stmt = stmt.where(ProjectSubmission.privacy_risk_level == privacy_risk_level)

        if sort == "highest_quality":
            stmt = stmt.order_by(
                desc(ProjectSubmission.quality_score),
                ProjectSubmission.updated_at.desc(),
            )
        elif sort == "newest_first":
            stmt = stmt.order_by(ProjectSubmission.updated_at.desc())
        else:
            stmt = stmt.order_by(
                ProjectSubmission.submitted_at.asc().nullslast(),
                ProjectSubmission.created_at.asc(),
            )

        stmt = stmt.limit(limit)
        return list(self.db.scalars(stmt).unique().all())

    def list_global_moderation_history(self, limit: int = 100) -> list[AdminModeration]:
        stmt = (
            select(AdminModeration)
            .options(
                joinedload(AdminModeration.submission).joinedload(
                    ProjectSubmission.generated_content
                ),
                joinedload(AdminModeration.submission).joinedload(ProjectSubmission.project),
            )
            .order_by(AdminModeration.created_at.desc())
            .limit(limit)
        )
        return list(self.db.scalars(stmt).unique().all())
