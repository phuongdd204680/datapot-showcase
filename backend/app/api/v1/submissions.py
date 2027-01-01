"""Submission workflow, Simulated AI, Privacy scanning/masking, and Student Consent endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.serializers import (
    build_simulation_metadata_dto,
    serialize_consent,
    serialize_generated_content,
    serialize_privacy_report,
    serialize_quality_evaluation,
    serialize_submission_full,
)
from app.core.database import get_db
from app.core.enums import SubmissionStatus
from app.core.security import ActorContext, get_current_actor
from app.schemas.simulator import (
    PrivacyMaskRequest,
    PrivacyMaskResponse,
    PrivacyScanResponse,
    SimulateAIRequest,
    SimulateAIResponse,
)
from app.schemas.submission import (
    ConsentSubmitRequest,
    ConsentSubmitResponse,
    ContentUpdateRequest,
    SubmissionFullDetailResponse,
    WithdrawRequest,
    WithdrawResponse,
)
from app.services.submission_service import SubmissionService

router = APIRouter(prefix="/submissions", tags=["Submissions & Simulated AI"])


@router.get("/{submission_id}", response_model=SubmissionFullDetailResponse)
def get_submission(
    submission_id: uuid.UUID,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> SubmissionFullDetailResponse:
    """Retrieve submission state, simulation results, privacy findings, and consent history."""
    submission, quality_eval = SubmissionService(db).get_submission_detail(
        actor=actor, submission_id=submission_id
    )
    return serialize_submission_full(submission, quality_eval=quality_eval)


@router.post("/{submission_id}/simulate-ai", response_model=SimulateAIResponse)
def simulate_ai(
    submission_id: uuid.UUID,
    payload: SimulateAIRequest | None = None,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> SimulateAIResponse:
    """T03 / T10: Run deterministic offline Simulated AI Engine on a student submission."""
    req = payload or SimulateAIRequest()
    submission, _privacy_scan, quality_eval = SubmissionService(db).run_ai_simulation(
        actor=actor,
        submission_id=submission_id,
        regenerate_mode=req.regenerate_mode,
    )
    assert submission.generated_content is not None
    return SimulateAIResponse(
        submission_id=submission.id,
        status=SubmissionStatus(submission.status),
        engine_version=submission.generated_content.engine_version,
        simulation_metadata=build_simulation_metadata_dto(),
        generated_content=serialize_generated_content(submission.generated_content),
        privacy_report=serialize_privacy_report(submission, include_resolved=False),
        quality_evaluation=serialize_quality_evaluation(submission, quality_eval),
    )


@router.patch("/{submission_id}/content", response_model=SimulateAIResponse)
def update_submission_content(
    submission_id: uuid.UUID,
    payload: ContentUpdateRequest,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> SimulateAIResponse:
    """T04 / T10: Save student edits to generated showcase content and recompute hash/scan/score."""
    submission, _privacy_scan, quality_eval = SubmissionService(db).update_generated_content(
        actor=actor,
        submission_id=submission_id,
        selected_title=payload.selected_title,
        executive_summary=payload.executive_summary,
        challenge_section=payload.challenge_section,
        solution_section=payload.solution_section,
        insights_section=payload.insights_section,
        social_caption=payload.social_caption,
    )
    assert submission.generated_content is not None
    return SimulateAIResponse(
        submission_id=submission.id,
        status=SubmissionStatus(submission.status),
        engine_version=submission.generated_content.engine_version,
        simulation_metadata=build_simulation_metadata_dto(),
        generated_content=serialize_generated_content(submission.generated_content),
        privacy_report=serialize_privacy_report(submission, include_resolved=False),
        quality_evaluation=serialize_quality_evaluation(submission, quality_eval),
    )


@router.post("/{submission_id}/privacy/scan", response_model=PrivacyScanResponse)
def scan_submission_privacy(
    submission_id: uuid.UUID,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> PrivacyScanResponse:
    """Re-run deterministic privacy scanner and quality rubric on current generated content."""
    submission, _privacy_scan, quality_eval = SubmissionService(db).scan_privacy(
        actor=actor, submission_id=submission_id
    )
    return PrivacyScanResponse(
        submission_id=submission.id,
        simulation_metadata=build_simulation_metadata_dto(),
        privacy_report=serialize_privacy_report(submission, include_resolved=False),
        quality_evaluation=serialize_quality_evaluation(submission, quality_eval),
    )


@router.post("/{submission_id}/privacy/mask", response_model=PrivacyMaskResponse)
def mask_submission_privacy(
    submission_id: uuid.UUID,
    payload: PrivacyMaskRequest,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> PrivacyMaskResponse:
    """Mask detected sensitive findings (ALL or SELECTED) while preserving raw notes separately."""
    submission, masked_count, _privacy_scan, quality_eval = SubmissionService(
        db
    ).mask_privacy_findings(
        actor=actor,
        submission_id=submission_id,
        mode=payload.mode,
        finding_ids=payload.finding_ids,
    )
    assert submission.generated_content is not None
    return PrivacyMaskResponse(
        submission_id=submission.id,
        masked_count=masked_count,
        content_hash=submission.generated_content.content_hash,
        simulation_metadata=build_simulation_metadata_dto(),
        generated_content=serialize_generated_content(submission.generated_content),
        privacy_report=serialize_privacy_report(submission, include_resolved=False),
        quality_evaluation=serialize_quality_evaluation(submission, quality_eval),
    )


@router.post("/{submission_id}/approve-content", response_model=ConsentSubmitResponse)
def approve_submission_content(
    submission_id: uuid.UUID,
    payload: ConsentSubmitRequest,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> ConsentSubmitResponse:
    """T05 / T11: Student signs 3-checkbox publishing consent and submits for Admin moderation."""
    submission, consent = SubmissionService(db).approve_content_and_submit(
        actor=actor,
        submission_id=submission_id,
        confirmed_ip_ownership=payload.confirmed_ip_ownership,
        confirmed_data_sanitized=payload.confirmed_data_sanitized,
        confirmed_publish_approval=payload.confirmed_publish_approval,
        approved_attribution_mode=payload.approved_attribution_mode,
        approved_content_hash=payload.approved_content_hash,
    )
    return ConsentSubmitResponse(
        submission_id=submission.id,
        status=SubmissionStatus(submission.status),
        consent_receipt=serialize_consent(consent),
    )


@router.post("/{submission_id}/withdraw", response_model=WithdrawResponse)
def withdraw_submission(
    submission_id: uuid.UUID,
    payload: WithdrawRequest | None = None,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> WithdrawResponse:
    """T06 (PENDING_REVIEW -> DRAFT) or T14b (PUBLISHED -> UNPUBLISHED revoking consent)."""
    req = payload or WithdrawRequest()
    submission = SubmissionService(db).withdraw_submission(
        actor=actor,
        submission_id=submission_id,
        reason=req.reason,
    )
    return WithdrawResponse(
        submission_id=submission.id,
        status=SubmissionStatus(submission.status),
    )
