"""Repository for Course, Student, and Project queries."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.course import Course
from app.models.project import Project
from app.models.student import Student
from app.models.submission import ProjectSubmission


class ProjectRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_course_by_code(self, code: str) -> Course | None:
        return self.db.scalar(select(Course).where(Course.code == code, Course.is_active.is_(True)))

    def get_student_by_id(self, student_id: uuid.UUID) -> Student | None:
        return self.db.get(Student, student_id)

    def get_project_with_details(self, project_id: uuid.UUID) -> Project | None:
        stmt = (
            select(Project)
            .where(Project.id == project_id)
            .options(
                joinedload(Project.course),
                joinedload(Project.student),
                joinedload(Project.submission).joinedload(ProjectSubmission.generated_content),
                joinedload(Project.submission).joinedload(ProjectSubmission.privacy_findings),
                joinedload(Project.submission).joinedload(ProjectSubmission.consents),
                joinedload(Project.submission).joinedload(ProjectSubmission.moderations),
                joinedload(Project.submission).joinedload(ProjectSubmission.publication_record),
            )
            .execution_options(populate_existing=True)
        )
        return self.db.scalars(stmt).unique().first()

    def list_projects_by_student(self, student_id: uuid.UUID) -> list[Project]:
        stmt = (
            select(Project)
            .where(Project.student_id == student_id)
            .options(
                joinedload(Project.course),
                joinedload(Project.student),
                joinedload(Project.submission).joinedload(ProjectSubmission.generated_content),
                joinedload(Project.submission).joinedload(ProjectSubmission.publication_record),
            )
            .order_by(Project.updated_at.desc())
        )
        return list(self.db.scalars(stmt).unique().all())

    def slug_exists(self, slug: str) -> bool:
        return self.db.scalar(select(Project.id).where(Project.slug == slug)) is not None
