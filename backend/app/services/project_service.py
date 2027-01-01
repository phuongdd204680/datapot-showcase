"""Domain service for Project intake, raw draft updates, and static screenshot management."""

from __future__ import annotations

import logging
import re
import unicodedata
import uuid
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy.orm import Session

from app.core.enums import (
    AttributionMode,
    CohortType,
    CourseCode,
    DataOrigin,
    ModerationAction,
    PrivacyRiskLevel,
    SubmissionStatus,
)
from app.core.errors import DomainError
from app.core.security import ActorContext, verify_owner_or_admin, verify_strict_owner
from app.models.admin_moderation import AdminModeration
from app.models.project import Project
from app.models.stored_image import StoredImage
from app.models.submission import ProjectSubmission
from app.repositories.project_repo import ProjectRepository
from app.services.hashing import compute_content_hash
from app.services.state_machine import StateMachine, TransitionCommand
from app.services.storage_service import StorageService

logger = logging.getLogger("app.services.project")

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def sanitize_plain_text(value: str) -> str:
    """Strip raw HTML tags and control characters from user-supplied prose."""
    cleaned = _CONTROL_CHAR_RE.sub("", value)
    cleaned = _HTML_TAG_RE.sub("", cleaned)
    return cleaned.strip()


def slugify_text(text: str) -> str:
    """Convert Vietnamese/English text into a clean ASCII URL slug."""
    replaced = text.replace("đ", "d").replace("Đ", "D")
    normalized = unicodedata.normalize("NFKD", replaced).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", normalized.lower()).strip("-")
    return slug[:120] or "datapot-project"


class ProjectService:
    def __init__(self, db: Session, storage: StorageService | None = None) -> None:
        self.db = db
        self.repo = ProjectRepository(db)
        self.storage = storage or StorageService()

    def create_project(
        self,
        *,
        actor: ActorContext,
        course_code: CourseCode,
        industry_domain: str,
        tools_tags: list[str],
        data_origin: DataOrigin,
        attribution_mode: AttributionMode | None,
        raw_problem_note: str,
        raw_approach_note: str,
        raw_insights_note: str,
    ) -> Project:
        """T01: Create Project + initial DRAFT ProjectSubmission + audit event."""
        StateMachine.validate_transition(None, TransitionCommand.CREATE_PROJECT, actor.role)
        assert actor.student_id is not None

        student = self.repo.get_student_by_id(actor.student_id)
        if student is None:
            raise DomainError(
                code="RESOURCE_NOT_FOUND",
                message="Student profile not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        course = self.repo.get_course_by_code(course_code.value)
        if course is None:
            raise DomainError(
                code="RESOURCE_NOT_FOUND",
                message=f"Course '{course_code.value}' was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        # BR-05: CORPORATE cohort defaults to ANONYMIZED_ORG when not explicitly specified
        resolved_attribution = attribution_mode
        if resolved_attribution is None:
            resolved_attribution = (
                AttributionMode.ANONYMIZED_ORG
                if student.cohort_type == CohortType.CORPORATE.value
                else AttributionMode.FULL_PROFILE
            )

        base_slug = slugify_text(f"{course.category_slug}-{industry_domain}")
        slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"
        while self.repo.slug_exists(slug):
            slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"

        initial_risk = (
            PrivacyRiskLevel.MEDIUM.value
            if student.cohort_type == CohortType.CORPORATE.value
            else PrivacyRiskLevel.LOW.value
        )

        project = Project(
            student_id=student.id,
            course_id=course.id,
            slug=slug,
            industry_domain=sanitize_plain_text(industry_domain),
            tools_tags=[sanitize_plain_text(t) for t in tools_tags if sanitize_plain_text(t)],
            data_origin=data_origin.value,
            attribution_mode=resolved_attribution.value,
            raw_problem_note=sanitize_plain_text(raw_problem_note),
            raw_approach_note=sanitize_plain_text(raw_approach_note),
            raw_insights_note=sanitize_plain_text(raw_insights_note),
            screenshots=[],
            reward_granted=False,
        )
        self.db.add(project)
        self.db.flush()

        submission = ProjectSubmission(
            project_id=project.id,
            student_id=student.id,
            status=SubmissionStatus.DRAFT.value,
            revision_number=1,
            privacy_risk_level=initial_risk,
            quality_score=0,
            quality_breakdown={},
            improvement_recommendations=[],
        )
        self.db.add(submission)
        self.db.flush()

        audit = AdminModeration(
            submission_id=submission.id,
            actor_persona_key=actor.persona_key,
            actor_name=actor.display_name,
            actor_role=actor.role.value,
            action=ModerationAction.CREATE_DRAFT.value,
            from_status=None,
            to_status=SubmissionStatus.DRAFT.value,
            note="Initial project draft created.",
        )
        self.db.add(audit)
        self.db.commit()

        logger.info(
            "Project draft created",
            extra={
                "event": "submission.transition",
                "submission_id": str(submission.id),
                "from_status": None,
                "to_status": SubmissionStatus.DRAFT.value,
            },
        )
        loaded = self.repo.get_project_with_details(project.id)
        assert loaded is not None
        return loaded

    def list_my_projects(self, actor: ActorContext) -> list[Project]:
        assert actor.student_id is not None
        return self.repo.list_projects_by_student(actor.student_id)

    def get_project(self, *, actor: ActorContext, project_id: uuid.UUID) -> Project:
        project = self.repo.get_project_with_details(project_id)
        if project is None:
            raise DomainError(
                code="RESOURCE_NOT_FOUND",
                message="Project not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        verify_owner_or_admin(actor, project.student_id)
        return project

    def update_project(
        self,
        *,
        actor: ActorContext,
        project_id: uuid.UUID,
        course_code: CourseCode | None = None,
        industry_domain: str | None = None,
        tools_tags: list[str] | None = None,
        data_origin: DataOrigin | None = None,
        attribution_mode: AttributionMode | None = None,
        raw_problem_note: str | None = None,
        raw_approach_note: str | None = None,
        raw_insights_note: str | None = None,
    ) -> Project:
        """T02: Update raw metadata/notes while submission is in editable state."""
        project = self.repo.get_project_with_details(project_id)
        if project is None or project.submission is None:
            raise DomainError(
                code="RESOURCE_NOT_FOUND",
                message="Project not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        verify_strict_owner(actor, project.student_id)

        current_status = SubmissionStatus(project.submission.status)
        StateMachine.validate_transition(
            current_status, TransitionCommand.UPDATE_RAW_PROJECT, actor.role
        )

        if course_code is not None:
            course = self.repo.get_course_by_code(course_code.value)
            if course is None:
                raise DomainError(
                    code="RESOURCE_NOT_FOUND",
                    message=f"Course '{course_code.value}' was not found.",
                    status_code=status.HTTP_404_NOT_FOUND,
                )
            project.course_id = course.id

        if industry_domain is not None:
            project.industry_domain = sanitize_plain_text(industry_domain)
        if tools_tags is not None:
            project.tools_tags = [sanitize_plain_text(t) for t in tools_tags if sanitize_plain_text(t)]
        if data_origin is not None:
            project.data_origin = data_origin.value
        if attribution_mode is not None:
            project.attribution_mode = attribution_mode.value
        if raw_problem_note is not None:
            project.raw_problem_note = sanitize_plain_text(raw_problem_note)
        if raw_approach_note is not None:
            project.raw_approach_note = sanitize_plain_text(raw_approach_note)
        if raw_insights_note is not None:
            project.raw_insights_note = sanitize_plain_text(raw_insights_note)

        # Recompute content_hash if generated_content already exists and attribution changed
        if project.submission.generated_content is not None:
            gc = project.submission.generated_content
            gc.content_hash = compute_content_hash(
                selected_title=gc.selected_title,
                executive_summary=gc.executive_summary,
                challenge_section=gc.challenge_section,
                solution_section=gc.solution_section,
                insights_section=gc.insights_section,
                social_caption=gc.social_caption,
                screenshot_filenames=[item["filename"] for item in project.screenshots],
                attribution_mode=project.attribution_mode,
            )

        project.updated_at = datetime.now(UTC)
        self.db.commit()
        loaded = self.repo.get_project_with_details(project.id)
        assert loaded is not None
        return loaded

    def delete_draft_project(self, *, actor: ActorContext, project_id: uuid.UUID) -> None:
        """Delete a DRAFT project owned by the student (non-DRAFT deletion is forbidden)."""
        project = self.repo.get_project_with_details(project_id)
        if project is None or project.submission is None:
            raise DomainError(
                code="RESOURCE_NOT_FOUND",
                message="Project not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        verify_strict_owner(actor, project.student_id)

        if project.submission.status != SubmissionStatus.DRAFT.value:
            raise DomainError(
                code="INVALID_STATE_TRANSITION",
                message="Only DRAFT projects can be deleted.",
                status_code=status.HTTP_409_CONFLICT,
                details={"current_status": project.submission.status},
            )

        # Capture uploaded filenames before deleting project so orphaned files are cleaned up
        uploaded_filenames = [
            str(item.get("filename", ""))
            for item in (project.screenshots or [])
            if item.get("filename")
        ]

        # Clean up audit rows attached to the DRAFT before deleting project
        for mod in list(project.submission.moderations):
            self.db.delete(mod)
        for fname in uploaded_filenames:
            if not self.storage.is_sample_filename(fname):
                stored_img = self.db.get(StoredImage, fname)
                if stored_img is not None:
                    self.db.delete(stored_img)
        self.db.flush()
        self.db.delete(project)
        self.db.commit()

        for fname in uploaded_filenames:
            self.storage.delete_uploaded_file(fname)

    def add_screenshot(
        self,
        *,
        actor: ActorContext,
        project_id: uuid.UUID,
        original_filename: str | None = None,
        payload: bytes | None = None,
        sample_key: str | None = None,
        is_redacted: bool = False,
        caption: str = "",
    ) -> tuple[dict[str, object], int]:
        """Upload a validated raster screenshot or attach a synthetic demo sample (max 3)."""
        project = self.repo.get_project_with_details(project_id)
        if project is None or project.submission is None:
            raise DomainError(
                code="RESOURCE_NOT_FOUND",
                message="Project not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        verify_strict_owner(actor, project.student_id)

        current_status = SubmissionStatus(project.submission.status)
        StateMachine.assert_editable(current_status, content_only=False)

        existing = list(project.screenshots or [])
        if len(existing) >= 3:
            raise DomainError(
                code="MAX_SCREENSHOTS_EXCEEDED",
                message="A maximum of 3 screenshots can be attached to a project.",
                status_code=status.HTTP_400_BAD_REQUEST,
                details={"max_screenshots": 3},
            )

        if sample_key:
            stored = self.storage.attach_sample(
                sample_key=sample_key,
                is_redacted=is_redacted,
                caption=sanitize_plain_text(caption),
            )
        elif payload is not None and original_filename is not None:
            stored = self.storage.validate_and_save_upload(
                original_filename=original_filename,
                payload=payload,
                is_redacted=is_redacted,
                caption=sanitize_plain_text(caption),
            )
            disk_path, media_type = self.storage.resolve_readable_file(stored.filename)
            self.db.merge(
                StoredImage(
                    filename=stored.filename,
                    media_type=media_type,
                    content=disk_path.read_bytes(),
                )
            )
        else:
            raise DomainError(
                code="BAD_REQUEST",
                message="Provide either an image file upload or a sample_key.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        image_dict = stored.to_dict()
        existing.append(image_dict)
        project.screenshots = existing
        project.updated_at = datetime.now(UTC)

        if project.submission.generated_content is not None:
            gc = project.submission.generated_content
            gc.content_hash = compute_content_hash(
                selected_title=gc.selected_title,
                executive_summary=gc.executive_summary,
                challenge_section=gc.challenge_section,
                solution_section=gc.solution_section,
                insights_section=gc.insights_section,
                social_caption=gc.social_caption,
                screenshot_filenames=[item["filename"] for item in existing],
                attribution_mode=project.attribution_mode,
            )

        self.db.commit()
        return image_dict, len(existing)

    def remove_screenshot(
        self,
        *,
        actor: ActorContext,
        project_id: uuid.UUID,
        image_id: str,
    ) -> int:
        """Remove an attached screenshot while in an editable state."""
        project = self.repo.get_project_with_details(project_id)
        if project is None or project.submission is None:
            raise DomainError(
                code="RESOURCE_NOT_FOUND",
                message="Project not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        verify_strict_owner(actor, project.student_id)

        current_status = SubmissionStatus(project.submission.status)
        StateMachine.assert_editable(current_status, content_only=False)

        existing = list(project.screenshots or [])
        removed_items = [item for item in existing if item.get("id") == image_id]
        updated = [item for item in existing if item.get("id") != image_id]
        if len(updated) == len(existing):
            raise DomainError(
                code="RESOURCE_NOT_FOUND",
                message=f"Screenshot '{image_id}' was not found on this project.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        project.screenshots = updated
        project.updated_at = datetime.now(UTC)
        if project.submission.generated_content is not None:
            gc = project.submission.generated_content
            gc.content_hash = compute_content_hash(
                selected_title=gc.selected_title,
                executive_summary=gc.executive_summary,
                challenge_section=gc.challenge_section,
                solution_section=gc.solution_section,
                insights_section=gc.insights_section,
                social_caption=gc.social_caption,
                screenshot_filenames=[item["filename"] for item in updated],
                attribution_mode=project.attribution_mode,
            )

        remaining_filenames = {str(item.get("filename", "")) for item in updated}
        for removed in removed_items:
            fname = str(removed.get("filename", ""))
            if fname and fname not in remaining_filenames and not self.storage.is_sample_filename(fname):
                stored_img = self.db.get(StoredImage, fname)
                if stored_img is not None:
                    self.db.delete(stored_img)

        self.db.commit()

        for removed in removed_items:
            fname = str(removed.get("filename", ""))
            if fname and fname not in remaining_filenames:
                self.storage.delete_uploaded_file(fname)
        return len(updated)
