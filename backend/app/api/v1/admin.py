"""Admin Moderation, Publication, Highlight, Takedown, Restore, and Audit History routers."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.v1.serializers import serialize_submission_full
from app.core.database import get_db
from app.core.enums import CohortType, CourseCode, PrivacyRiskLevel, SubmissionStatus
from app.core.security import ActorContext, require_admin
from app.schemas.moderation import (
    AdminApproveRequest,
    AdminApproveResponse,
    AdminPublishRequest,
    AdminPublishResponse,
    AdminRejectRequest,
    AdminRejectResponse,
    AdminRestoreRequest,
    AdminRestoreResponse,
    AdminRevisionRequest,
    AdminRevisionResponse,
    AdminUnpublishRequest,
    AdminUnpublishResponse,
    GlobalModerationHistoryItemDTO,
    GlobalModerationHistoryResponse,
    HighlightToggleRequest,
    HighlightToggleResponse,
    ModerationQueueItemDTO,
    ModerationQueueResponse,
    PublishedRecordDTO,
)
from app.schemas.submission import SubmissionFullDetailResponse
from app.services.moderation_service import ModerationService
from app.services.submission_service import SubmissionService

router = APIRouter(prefix="/admin", tags=["Admin Moderation & Publication"])


@router.get("/submissions", response_model=ModerationQueueResponse)
def list_moderation_queue(
    status: SubmissionStatus | None = Query(default=None),
    course_code: CourseCode | None = Query(default=None),
    cohort_type: CohortType | None = Query(default=None),
    privacy_risk_level: PrivacyRiskLevel | None = Query(default=None),
    sort: str = Query(default="oldest_first"),
    limit: int = Query(default=100, ge=1, le=200),
    _actor: ActorContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ModerationQueueResponse:
    """List filterable Admin Moderation Queue."""
    rows = ModerationService(db).list_queue(
        status_filter=status.value if status else None,
        course_code=course_code.value if course_code else None,
        cohort_type=cohort_type.value if cohort_type else None,
        privacy_risk_level=privacy_risk_level.value if privacy_risk_level else None,
        sort=sort,
        limit=limit,
    )
    items: list[ModerationQueueItemDTO] = []
    for sub in rows:
        gc = sub.generated_content
        active_consent = next((c for c in (sub.consents or []) if c.is_active), None)
        pub = sub.publication_record
        items.append(
            ModerationQueueItemDTO(
                submission_id=sub.id,
                project_id=sub.project_id,
                selected_title=gc.selected_title if gc is not None else None,
                student_name=sub.student.full_name,
                cohort_type=CohortType(sub.student.cohort_type),
                cohort_code=sub.student.cohort_code,
                course_code=CourseCode(sub.project.course.code),
                privacy_risk_level=PrivacyRiskLevel(sub.privacy_risk_level),
                quality_score=sub.quality_score,
                status=SubmissionStatus(sub.status),
                consent_version=active_consent.consent_version if active_consent else None,
                is_highlighted=bool(pub.is_highlighted) if pub and pub.is_active else False,
                submitted_at=sub.submitted_at,
                updated_at=sub.updated_at,
            )
        )
    return ModerationQueueResponse(total=len(items), items=items)


@router.get("/submissions/{submission_id}", response_model=SubmissionFullDetailResponse)
def get_admin_submission_inspector(
    submission_id: uuid.UUID,
    actor: ActorContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> SubmissionFullDetailResponse:
    """Full Admin Moderation & Consent Inspector view."""
    submission, quality_eval = SubmissionService(db).get_submission_detail(
        actor=actor, submission_id=submission_id
    )
    return serialize_submission_full(
        submission, quality_eval=quality_eval, include_resolved_findings=True
    )


@router.post("/submissions/{submission_id}/approve", response_model=AdminApproveResponse)
def approve_submission(
    submission_id: uuid.UUID,
    payload: AdminApproveRequest | None = None,
    actor: ActorContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminApproveResponse:
    """T07: Approve a PENDING_REVIEW submission after verifying consent and privacy safety."""
    req = payload or AdminApproveRequest()
    submission, event = ModerationService(db).approve_submission(
        actor=actor,
        submission_id=submission_id,
        note=req.note,
    )
    assert submission.reviewed_at is not None
    return AdminApproveResponse(
        submission_id=submission.id,
        status=SubmissionStatus(submission.status),
        moderation_event_id=event.id,
        reviewed_at=submission.reviewed_at,
    )


@router.post(
    "/submissions/{submission_id}/request-revision",
    response_model=AdminRevisionResponse,
)
def request_submission_revision(
    submission_id: uuid.UUID,
    payload: AdminRevisionRequest,
    actor: ActorContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminRevisionResponse:
    """T08 / T13: Return submission to student with mandatory feedback and invalidate prior consent."""
    submission = ModerationService(db).request_revision(
        actor=actor,
        submission_id=submission_id,
        reason_category=payload.reason_category,
        note=payload.note,
    )
    assert submission.latest_feedback is not None
    return AdminRevisionResponse(
        submission_id=submission.id,
        status=SubmissionStatus(submission.status),
        revision_number=submission.revision_number,
        latest_feedback=submission.latest_feedback,
    )


@router.post("/submissions/{submission_id}/reject", response_model=AdminRejectResponse)
def reject_submission(
    submission_id: uuid.UUID,
    payload: AdminRejectRequest,
    actor: ActorContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminRejectResponse:
    """T09: Permanently reject a PENDING_REVIEW submission with documented reason."""
    submission = ModerationService(db).reject_submission(
        actor=actor,
        submission_id=submission_id,
        reason_category=payload.reason_category,
        note=payload.note,
    )
    assert submission.latest_feedback is not None
    assert submission.reviewed_at is not None
    return AdminRejectResponse(
        submission_id=submission.id,
        status=SubmissionStatus(submission.status),
        latest_feedback=submission.latest_feedback,
        reviewed_at=submission.reviewed_at,
    )


@router.post("/submissions/{submission_id}/publish", response_model=AdminPublishResponse)
def publish_submission(
    submission_id: uuid.UUID,
    payload: AdminPublishRequest | None = None,
    actor: ActorContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminPublishResponse:
    """T12 (or atomic T07+T12): Publish approved submission and award points/badge idempotently."""
    req = payload or AdminPublishRequest()
    submission, pub, reward_issued_now = ModerationService(db).publish_submission(
        actor=actor,
        submission_id=submission_id,
        is_highlighted=req.is_highlighted,
        approve_and_publish=req.approve_and_publish,
        note=req.note,
    )
    return AdminPublishResponse(
        submission_id=submission.id,
        status=SubmissionStatus(submission.status),
        publication=PublishedRecordDTO(
            publication_id=pub.id,
            public_slug=pub.public_slug,
            is_highlighted=pub.is_highlighted,
            badge_code=pub.badge_code,
            published_at=pub.published_at,
        ),
        reward_issued_now=reward_issued_now,
        student_total_points=submission.student.showcase_points,
    )


@router.patch(
    "/publications/{submission_id}/highlight",
    response_model=HighlightToggleResponse,
)
def toggle_publication_highlight(
    submission_id: uuid.UUID,
    payload: HighlightToggleRequest,
    actor: ActorContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> HighlightToggleResponse:
    """Toggle Featured Highlight state on a PUBLISHED showcase item."""
    pub = ModerationService(db).toggle_highlight(
        actor=actor,
        submission_id=submission_id,
        is_highlighted=payload.is_highlighted,
    )
    return HighlightToggleResponse(
        submission_id=pub.submission_id,
        public_slug=pub.public_slug,
        is_highlighted=pub.is_highlighted,
    )


@router.post(
    "/publications/{submission_id}/unpublish",
    response_model=AdminUnpublishResponse,
)
def unpublish_submission(
    submission_id: uuid.UUID,
    payload: AdminUnpublishRequest,
    actor: ActorContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminUnpublishResponse:
    """T14a: Administrative takedown removing item immediately from Public Showcase."""
    submission = ModerationService(db).unpublish_submission(
        actor=actor,
        submission_id=submission_id,
        reason_category=payload.reason_category,
        note=payload.note,
    )
    return AdminUnpublishResponse(
        submission_id=submission.id,
        status=SubmissionStatus(submission.status),
    )


@router.post(
    "/publications/{submission_id}/restore",
    response_model=AdminRestoreResponse,
)
def restore_unpublished_submission(
    submission_id: uuid.UUID,
    payload: AdminRestoreRequest | None = None,
    actor: ActorContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminRestoreResponse:
    """T15: Restore admin-unpublished submission to APPROVED (blocked if consent withdrawn)."""
    req = payload or AdminRestoreRequest()
    submission = ModerationService(db).restore_unpublished(
        actor=actor,
        submission_id=submission_id,
        note=req.note,
    )
    return AdminRestoreResponse(
        submission_id=submission.id,
        status=SubmissionStatus(submission.status),
    )


@router.get("/moderation-history", response_model=GlobalModerationHistoryResponse)
def get_global_moderation_history(
    limit: int = Query(default=100, ge=1, le=200),
    _actor: ActorContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> GlobalModerationHistoryResponse:
    """Return global append-only chronological moderation audit log."""
    events = ModerationService(db).list_global_history(limit=limit)
    items = [
        GlobalModerationHistoryItemDTO(
            id=ev.id,
            submission_id=ev.submission_id,
            project_slug=ev.submission.project.slug,
            selected_title=(
                ev.submission.generated_content.selected_title
                if ev.submission.generated_content is not None
                else None
            ),
            actor_persona_key=ev.actor_persona_key,
            actor_name=ev.actor_name,
            actor_role=ev.actor_role,
            action=ev.action,
            from_status=ev.from_status,
            to_status=ev.to_status,
            reason_category=ev.reason_category,
            note=ev.note,
            created_at=ev.created_at,
        )
        for ev in events
    ]
    return GlobalModerationHistoryResponse(total=len(items), items=items)
