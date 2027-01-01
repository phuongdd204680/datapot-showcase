"""Domain service for Admin Moderation, Publication, Takedown, Restore, and Rewards."""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy.orm import Session

from app.core.enums import (
    CohortType,
    DataOrigin,
    ModerationAction,
    SubmissionStatus,
)
from app.core.errors import DomainError
from app.core.security import ActorContext
from app.models.admin_moderation import AdminModeration
from app.models.publication_record import PublicationRecord
from app.models.student_consent import StudentConsent
from app.models.submission import ProjectSubmission
from app.repositories.submission_repo import SubmissionRepository
from app.services.project_service import sanitize_plain_text, slugify_text
from app.services.state_machine import StateMachine, TransitionCommand
from app.simulator.engine import SimulatedAIEngine

logger = logging.getLogger("app.services.moderation")

SHOWCASE_REWARD_POINTS = 100


class ModerationService:
    def __init__(self, db: Session, simulator: SimulatedAIEngine | None = None) -> None:
        self.db = db
        self.repo = SubmissionRepository(db)
        self.simulator = simulator or SimulatedAIEngine()

    def _get_submission_or_404(self, submission_id: uuid.UUID) -> ProjectSubmission:
        submission = self.repo.get_submission_full(submission_id)
        if submission is None:
            raise DomainError(
                code="RESOURCE_NOT_FOUND",
                message="Submission not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return submission

    def _assert_active_matching_consent_and_clean_privacy(
        self, submission: ProjectSubmission
    ) -> StudentConsent:
        gc = submission.generated_content
        if gc is None:
            raise DomainError(
                code="STUDENT_CONSENT_SUBMISSION_REQUIRED",
                message="Submission has no generated showcase content.",
                status_code=status.HTTP_409_CONFLICT,
            )

        active_consent = self.repo.get_active_consent(submission.id)
        if active_consent is None or active_consent.withdrawn_at is not None:
            raise DomainError(
                code="STUDENT_CONSENT_SUBMISSION_REQUIRED",
                message="An active, non-withdrawn student consent record is required.",
                status_code=status.HTTP_409_CONFLICT,
            )

        if active_consent.approved_content_hash != gc.content_hash:
            raise DomainError(
                code="INVALID_OR_STALE_STUDENT_CONSENT",
                message="Active student consent hash does not match current content hash.",
                status_code=status.HTTP_409_CONFLICT,
            )

        screenshots = submission.project.screenshots or []
        privacy_scan, _ = self.simulator.scan_and_score(
            fields={
                "selected_title": gc.selected_title,
                "executive_summary": gc.executive_summary,
                "challenge_section": gc.challenge_section,
                "solution_section": gc.solution_section,
                "insights_section": gc.insights_section,
                "social_caption": gc.social_caption,
            },
            tools_tags=submission.project.tools_tags or [],
            cohort_type=CohortType(submission.student.cohort_type),
            data_origin=DataOrigin(submission.project.data_origin),
            screenshot_count=len(screenshots),
            has_redacted_screenshot=any(bool(s.get("is_redacted")) for s in screenshots),
        )
        if privacy_scan.open_critical_count > 0:
            raise DomainError(
                code="UNRESOLVED_CRITICAL_PRIVACY_FINDINGS",
                message="Cannot approve or publish while CRITICAL privacy findings remain open.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                details={"open_critical_count": privacy_scan.open_critical_count},
            )

        return active_consent

    def list_queue(
        self,
        *,
        status_filter: str | None = None,
        course_code: str | None = None,
        cohort_type: str | None = None,
        privacy_risk_level: str | None = None,
        sort: str = "oldest_first",
        limit: int = 100,
    ) -> list[ProjectSubmission]:
        return self.repo.list_moderation_queue(
            status_filter=status_filter,
            course_code=course_code,
            cohort_type=cohort_type,
            privacy_risk_level=privacy_risk_level,
            sort=sort,
            limit=limit,
        )

    def get_submission_inspector(self, submission_id: uuid.UUID) -> ProjectSubmission:
        return self._get_submission_or_404(submission_id)

    def list_global_history(self, limit: int = 100) -> list[AdminModeration]:
        return self.repo.list_global_moderation_history(limit=limit)

    def approve_submission(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        note: str | None = None,
        commit: bool = True,
    ) -> tuple[ProjectSubmission, AdminModeration]:
        """T07: PENDING_REVIEW -> APPROVED."""
        submission = self._get_submission_or_404(submission_id)
        from_status = SubmissionStatus(submission.status)
        target_status = StateMachine.validate_transition(
            from_status, TransitionCommand.ADMIN_APPROVE, actor.role
        )
        self._assert_active_matching_consent_and_clean_privacy(submission)

        now = datetime.now(UTC)
        submission.status = target_status.value
        submission.reviewed_at = now
        submission.updated_at = now

        event = AdminModeration(
            submission_id=submission.id,
            actor_persona_key=actor.persona_key,
            actor_name=actor.display_name,
            actor_role=actor.role.value,
            action=ModerationAction.APPROVE.value,
            from_status=from_status.value,
            to_status=target_status.value,
            note=sanitize_plain_text(note or "") or "Approved by moderator.",
        )
        self.db.add(event)
        self.db.flush()

        if commit:
            self.db.commit()

        logger.info(
            "Submission approved by moderator",
            extra={
                "event": "submission.transition",
                "submission_id": str(submission.id),
                "from_status": from_status.value,
                "to_status": target_status.value,
            },
        )
        return self._get_submission_or_404(submission.id), event

    def request_revision(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        reason_category: str,
        note: str,
    ) -> ProjectSubmission:
        """T08 / T13: PENDING_REVIEW or APPROVED -> REVISION_REQUESTED."""
        submission = self._get_submission_or_404(submission_id)
        from_status = SubmissionStatus(submission.status)
        target_status = StateMachine.validate_transition(
            from_status, TransitionCommand.ADMIN_REQUEST_REVISION, actor.role
        )

        clean_category = sanitize_plain_text(reason_category)
        clean_note = sanitize_plain_text(note)
        if not clean_category or len(clean_note) < 10:
            raise DomainError(
                code="VALIDATION_ERROR",
                message="Requesting revision requires a reason_category and feedback note of at least 10 characters.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        # Invalidate prior student consent so student must explicitly re-consent after editing (BR-07)
        active_consent = self.repo.get_active_consent(submission.id)
        if active_consent is not None:
            active_consent.is_active = False

        now = datetime.now(UTC)
        submission.status = target_status.value
        submission.revision_number += 1
        submission.latest_feedback = clean_note
        submission.reviewed_at = now
        submission.updated_at = now

        event = AdminModeration(
            submission_id=submission.id,
            actor_persona_key=actor.persona_key,
            actor_name=actor.display_name,
            actor_role=actor.role.value,
            action=ModerationAction.REQUEST_REVISION.value,
            from_status=from_status.value,
            to_status=target_status.value,
            reason_category=clean_category,
            note=clean_note,
        )
        self.db.add(event)
        self.db.commit()

        logger.info(
            "Revision requested by moderator",
            extra={
                "event": "submission.transition",
                "submission_id": str(submission.id),
                "from_status": from_status.value,
                "to_status": target_status.value,
            },
        )
        return self._get_submission_or_404(submission.id)

    def reject_submission(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        reason_category: str,
        note: str,
    ) -> ProjectSubmission:
        """T09: PENDING_REVIEW -> REJECTED (terminal state, 0 points/badges)."""
        submission = self._get_submission_or_404(submission_id)
        from_status = SubmissionStatus(submission.status)
        target_status = StateMachine.validate_transition(
            from_status, TransitionCommand.ADMIN_REJECT, actor.role
        )

        clean_category = sanitize_plain_text(reason_category)
        clean_note = sanitize_plain_text(note)
        if not clean_category or len(clean_note) < 10:
            raise DomainError(
                code="VALIDATION_ERROR",
                message="Rejecting a submission requires a reason_category and explanation of at least 10 characters.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        now = datetime.now(UTC)
        submission.status = target_status.value
        submission.latest_feedback = clean_note
        submission.reviewed_at = now
        submission.updated_at = now

        event = AdminModeration(
            submission_id=submission.id,
            actor_persona_key=actor.persona_key,
            actor_name=actor.display_name,
            actor_role=actor.role.value,
            action=ModerationAction.REJECT.value,
            from_status=from_status.value,
            to_status=target_status.value,
            reason_category=clean_category,
            note=clean_note,
        )
        self.db.add(event)
        self.db.commit()

        logger.info(
            "Submission rejected by moderator",
            extra={
                "event": "submission.transition",
                "submission_id": str(submission.id),
                "from_status": from_status.value,
                "to_status": target_status.value,
            },
        )
        return self._get_submission_or_404(submission.id)

    def publish_submission(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        is_highlighted: bool = False,
        approve_and_publish: bool = False,
        note: str | None = None,
    ) -> tuple[ProjectSubmission, PublicationRecord, bool]:
        """T12 (or atomic T07+T12): Publish APPROVED submission, awarding +100 pts idempotently."""
        submission = self._get_submission_or_404(submission_id)

        approval_event: AdminModeration | None = None
        if approve_and_publish and submission.status == SubmissionStatus.PENDING_REVIEW.value:
            submission, approval_event = self.approve_submission(
                actor=actor,
                submission_id=submission.id,
                note=note or "Approved as part of atomic Approve & Publish.",
                commit=False,
            )

        from_status = SubmissionStatus(submission.status)
        target_status = StateMachine.validate_transition(
            from_status, TransitionCommand.ADMIN_PUBLISH, actor.role
        )
        active_consent = self._assert_active_matching_consent_and_clean_privacy(submission)

        if approval_event is None:
            approval_event = self.repo.get_latest_approval_moderation(submission.id)
        if approval_event is None:
            raise DomainError(
                code="INVALID_STATE_TRANSITION",
                message="Cannot publish without a prior admin approval audit record.",
                status_code=status.HTTP_409_CONFLICT,
            )

        now = datetime.now(UTC)
        gc = submission.generated_content
        assert gc is not None

        pub = submission.publication_record
        if pub is None:
            base_slug = slugify_text(gc.selected_title)
            public_slug = f"{base_slug}-{str(submission.project_id)[:6]}"
            while self.repo.public_slug_exists(public_slug):
                public_slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"

            pub = PublicationRecord(
                submission_id=submission.id,
                project_id=submission.project_id,
                consent_id=active_consent.id,
                approval_moderation_id=approval_event.id,
                public_slug=public_slug,
                is_active=True,
                is_highlighted=is_highlighted,
                badge_code=submission.project.course.badge_code,
                published_by=actor.display_name,
                published_at=now,
                updated_at=now,
            )
            self.db.add(pub)
        else:
            pub.consent_id = active_consent.id
            pub.approval_moderation_id = approval_event.id
            pub.is_active = True
            pub.is_highlighted = is_highlighted
            pub.published_by = actor.display_name
            pub.unpublished_at = None
            pub.unpublish_reason = None
            pub.updated_at = now

        # BR-09: Award +100 showcase points idempotently once per project
        reward_issued_now = False
        if not submission.project.reward_granted:
            submission.project.reward_granted = True
            submission.student.showcase_points += SHOWCASE_REWARD_POINTS
            reward_issued_now = True

        submission.status = target_status.value
        submission.updated_at = now

        publish_event = AdminModeration(
            submission_id=submission.id,
            actor_persona_key=actor.persona_key,
            actor_name=actor.display_name,
            actor_role=actor.role.value,
            action=ModerationAction.PUBLISH.value,
            from_status=from_status.value,
            to_status=target_status.value,
            note=sanitize_plain_text(note or "") or "Published to Public Showcase.",
        )
        self.db.add(publish_event)
        self.db.commit()

        logger.info(
            "Submission published to showcase",
            extra={
                "event": "submission.transition",
                "submission_id": str(submission.id),
                "from_status": from_status.value,
                "to_status": target_status.value,
                "reward_issued_now": reward_issued_now,
            },
        )
        reloaded = self._get_submission_or_404(submission.id)
        assert reloaded.publication_record is not None
        return reloaded, reloaded.publication_record, reward_issued_now

    def toggle_highlight(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        is_highlighted: bool,
    ) -> PublicationRecord:
        """Toggle Featured Highlight flag on an active PUBLISHED showcase item."""
        submission = self._get_submission_or_404(submission_id)
        if submission.status != SubmissionStatus.PUBLISHED.value or submission.publication_record is None:
            raise DomainError(
                code="INVALID_STATE_TRANSITION",
                message="Only PUBLISHED submissions can be highlighted.",
                status_code=status.HTTP_409_CONFLICT,
                details={"current_status": submission.status},
            )

        now = datetime.now(UTC)
        submission.publication_record.is_highlighted = is_highlighted
        submission.publication_record.updated_at = now

        event = AdminModeration(
            submission_id=submission.id,
            actor_persona_key=actor.persona_key,
            actor_name=actor.display_name,
            actor_role=actor.role.value,
            action=ModerationAction.TOGGLE_HIGHLIGHT.value,
            from_status=SubmissionStatus.PUBLISHED.value,
            to_status=SubmissionStatus.PUBLISHED.value,
            note=f"Set is_highlighted={is_highlighted}.",
        )
        self.db.add(event)
        self.db.commit()
        return submission.publication_record

    def unpublish_submission(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        reason_category: str,
        note: str,
    ) -> ProjectSubmission:
        """T14a: Admin takedown (PUBLISHED -> UNPUBLISHED)."""
        submission = self._get_submission_or_404(submission_id)
        from_status = SubmissionStatus(submission.status)
        target_status = StateMachine.validate_transition(
            from_status, TransitionCommand.ADMIN_UNPUBLISH, actor.role
        )

        clean_note = sanitize_plain_text(note)
        clean_category = sanitize_plain_text(reason_category)
        if len(clean_note) < 5:
            raise DomainError(
                code="VALIDATION_ERROR",
                message="Unpublishing requires an explanation note.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        now = datetime.now(UTC)
        if submission.publication_record is not None:
            submission.publication_record.is_active = False
            submission.publication_record.unpublished_at = now
            submission.publication_record.unpublish_reason = clean_note
            submission.publication_record.updated_at = now

        submission.status = target_status.value
        submission.updated_at = now

        event = AdminModeration(
            submission_id=submission.id,
            actor_persona_key=actor.persona_key,
            actor_name=actor.display_name,
            actor_role=actor.role.value,
            action=ModerationAction.UNPUBLISH.value,
            from_status=from_status.value,
            to_status=target_status.value,
            reason_category=clean_category or "ADMIN_TAKEDOWN",
            note=clean_note,
        )
        self.db.add(event)
        self.db.commit()
        return self._get_submission_or_404(submission.id)

    def restore_unpublished(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        note: str | None = None,
    ) -> ProjectSubmission:
        """T15: UNPUBLISHED -> APPROVED (blocked with 403 if student withdrew consent)."""
        submission = self._get_submission_or_404(submission_id)
        from_status = SubmissionStatus(submission.status)
        target_status = StateMachine.validate_transition(
            from_status, TransitionCommand.ADMIN_RESTORE_APPROVED, actor.role
        )

        latest_consent = self.repo.get_latest_consent(submission.id)
        if (
            latest_consent is None
            or not latest_consent.is_active
            or latest_consent.withdrawn_at is not None
        ):
            raise DomainError(
                code="STUDENT_CONSENT_REVOKED",
                message="Cannot restore submission because student publishing consent was revoked.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        now = datetime.now(UTC)
        submission.status = target_status.value
        submission.updated_at = now

        event = AdminModeration(
            submission_id=submission.id,
            actor_persona_key=actor.persona_key,
            actor_name=actor.display_name,
            actor_role=actor.role.value,
            action=ModerationAction.RESTORE_APPROVED.value,
            from_status=from_status.value,
            to_status=target_status.value,
            note=sanitize_plain_text(note or "") or "Restored to APPROVED queue by moderator.",
        )
        self.db.add(event)
        self.db.commit()
        return self._get_submission_or_404(submission.id)
