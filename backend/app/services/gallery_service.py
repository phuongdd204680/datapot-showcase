"""Strictly PUBLISHED-only Public Gallery service enforcing zero-leak projection."""

from __future__ import annotations

from fastapi import status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, joinedload

from app.core.enums import AttributionMode, SubmissionStatus
from app.core.errors import DomainError
from app.models.course import Course
from app.models.generated_content import GeneratedContent
from app.models.project import Project
from app.models.publication_record import PublicationRecord
from app.models.student import Student
from app.models.student_consent import StudentConsent
from app.models.submission import ProjectSubmission


def _build_author_display(
    student: Student,
    course: Course,
    project: Project,
    consent: StudentConsent,
) -> dict[str, str]:
    """Project safe public author attribution (suppressing employer when ANONYMIZED_ORG)."""
    attribution = consent.approved_attribution_mode
    if attribution == AttributionMode.ANONYMIZED_ORG.value:
        subtitle = f"Học viên Khóa Doanh nghiệp · {project.industry_domain}"
    else:
        role_part = student.job_title or "Học viên Datapot"
        subtitle = f"{role_part} · {student.cohort_code}"

    return {
        "display_name": student.full_name,
        "subtitle": subtitle,
        "attribution_mode": attribution,
        "badge_code": course.badge_code,
        "badge_name": course.badge_name,
    }


class GalleryService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _base_published_query(self):
        """Triple public visibility predicate (BR-08 / Invariant 3)."""
        return (
            select(PublicationRecord)
            .join(ProjectSubmission, PublicationRecord.submission_id == ProjectSubmission.id)
            .join(Project, PublicationRecord.project_id == Project.id)
            .join(Course, Project.course_id == Course.id)
            .join(StudentConsent, PublicationRecord.consent_id == StudentConsent.id)
            .join(GeneratedContent, GeneratedContent.submission_id == ProjectSubmission.id)
            .where(
                ProjectSubmission.status == SubmissionStatus.PUBLISHED.value,
                PublicationRecord.is_active.is_(True),
                StudentConsent.is_active.is_(True),
                StudentConsent.withdrawn_at.is_(None),
            )
            .options(
                joinedload(PublicationRecord.project).joinedload(Project.course),
                joinedload(PublicationRecord.project).joinedload(Project.student),
                joinedload(PublicationRecord.submission).joinedload(
                    ProjectSubmission.generated_content
                ),
                joinedload(PublicationRecord.consent),
            )
        )

    def _to_card_dto(self, pub: PublicationRecord) -> dict[str, object]:
        project = pub.project
        course = project.course
        student = project.student
        gc = pub.submission.generated_content
        assert gc is not None
        screenshots = project.screenshots or []
        thumbnail_url = screenshots[0]["url"] if screenshots else None

        return {
            "public_slug": pub.public_slug,
            "title": gc.selected_title,
            "executive_summary": gc.executive_summary,
            "course_code": course.code,
            "course_name": course.name,
            "industry_domain": project.industry_domain,
            "tools_tags": list(project.tools_tags or []),
            "thumbnail_url": thumbnail_url,
            "author_display": _build_author_display(student, course, project, pub.consent),
            "is_highlighted": pub.is_highlighted,
            "published_at": pub.published_at,
        }

    def list_courses(self) -> list[dict[str, object]]:
        courses = list(
            self.db.scalars(
                select(Course).where(Course.is_active.is_(True)).order_by(Course.display_order)
            ).all()
        )
        count_rows = self.db.execute(
            select(Course.code, func.count(PublicationRecord.id))
            .join(Project, Project.course_id == Course.id)
            .join(PublicationRecord, PublicationRecord.project_id == Project.id)
            .join(ProjectSubmission, PublicationRecord.submission_id == ProjectSubmission.id)
            .join(StudentConsent, PublicationRecord.consent_id == StudentConsent.id)
            .where(
                ProjectSubmission.status == SubmissionStatus.PUBLISHED.value,
                PublicationRecord.is_active.is_(True),
                StudentConsent.is_active.is_(True),
                StudentConsent.withdrawn_at.is_(None),
            )
            .group_by(Course.code)
        ).all()
        counts = {row[0]: int(row[1]) for row in count_rows}

        return [
            {
                "code": c.code,
                "name": c.name,
                "category_slug": c.category_slug,
                "description": c.description,
                "badge_code": c.badge_code,
                "badge_name": c.badge_name,
                "published_count": counts.get(c.code, 0),
            }
            for c in courses
        ]

    def list_highlights(self, limit: int = 6) -> list[dict[str, object]]:
        stmt = (
            self._base_published_query()
            .where(PublicationRecord.is_highlighted.is_(True))
            .order_by(desc(PublicationRecord.published_at))
            .limit(limit)
        )
        pubs = list(self.db.scalars(stmt).unique().all())
        return [self._to_card_dto(pub) for pub in pubs]

    def search_projects(
        self,
        *,
        q: str | None = None,
        course_code: str | None = None,
        industry_domain: str | None = None,
        tag: str | None = None,
        highlighted_only: bool = False,
        sort: str = "featured_first",
        page: int = 1,
        page_size: int = 12,
    ) -> dict[str, object]:
        stmt = self._base_published_query()
        if course_code:
            stmt = stmt.where(Course.code == course_code)
        if industry_domain:
            stmt = stmt.where(Project.industry_domain == industry_domain)
        if highlighted_only:
            stmt = stmt.where(PublicationRecord.is_highlighted.is_(True))

        if sort == "newest_first":
            stmt = stmt.order_by(desc(PublicationRecord.published_at))
        else:
            stmt = stmt.order_by(
                desc(PublicationRecord.is_highlighted),
                desc(PublicationRecord.published_at),
            )

        pubs = list(self.db.scalars(stmt).unique().all())

        # Apply case-insensitive keyword & tag filtering cleanly across PG & SQLite
        if q and q.strip():
            needle = q.strip().lower()
            pubs = [
                p
                for p in pubs
                if p.submission.generated_content is not None
                and (
                    needle in p.submission.generated_content.selected_title.lower()
                    or needle in p.submission.generated_content.executive_summary.lower()
                    or needle in p.project.industry_domain.lower()
                    or any(needle in str(t).lower() for t in (p.project.tools_tags or []))
                )
            ]

        if tag and tag.strip():
            tag_lower = tag.strip().lower()
            pubs = [
                p
                for p in pubs
                if any(str(t).lower() == tag_lower for t in (p.project.tools_tags or []))
            ]

        total = len(pubs)
        start = (page - 1) * page_size
        sliced = pubs[start : start + page_size]

        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": [self._to_card_dto(pub) for pub in sliced],
        }

    def get_project_detail(self, public_slug: str) -> dict[str, object]:
        stmt = self._base_published_query().where(PublicationRecord.public_slug == public_slug)
        pub = self.db.scalars(stmt).unique().first()
        if pub is None:
            raise DomainError(
                code="PROJECT_NOT_PUBLISHED",
                message="Requested showcase project was not found or is not publicly available.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        project = pub.project
        course = project.course
        student = project.student
        gc = pub.submission.generated_content
        assert gc is not None

        return {
            "public_slug": pub.public_slug,
            "title": gc.selected_title,
            "executive_summary": gc.executive_summary,
            "challenge_section": gc.challenge_section,
            "solution_section": gc.solution_section,
            "insights_section": gc.insights_section,
            "social_caption": gc.social_caption,
            "course_code": course.code,
            "course_name": course.name,
            "industry_domain": project.industry_domain,
            "tools_tags": list(project.tools_tags or []),
            "screenshots": list(project.screenshots or []),
            "author_display": _build_author_display(student, course, project, pub.consent),
            "is_highlighted": pub.is_highlighted,
            "published_at": pub.published_at,
        }
