"""Unit tests for formal Submission State Machine (T01-T15) and invalid transition guards."""

from __future__ import annotations

import pytest

from app.core.enums import SubmissionStatus, UserRole
from app.core.errors import DomainError
from app.services.state_machine import StateMachine, TransitionCommand


@pytest.mark.parametrize(
    "from_status,command,role,expected_to",
    [
        (None, TransitionCommand.CREATE_PROJECT, UserRole.STUDENT, SubmissionStatus.DRAFT),
        (SubmissionStatus.DRAFT, TransitionCommand.UPDATE_RAW_PROJECT, UserRole.STUDENT, SubmissionStatus.DRAFT),
        (SubmissionStatus.DRAFT, TransitionCommand.SIMULATE_AI, UserRole.STUDENT, SubmissionStatus.AI_GENERATED),
        (SubmissionStatus.AI_GENERATED, TransitionCommand.EDIT_OR_MASK_CONTENT, UserRole.STUDENT, SubmissionStatus.AI_GENERATED),
        (SubmissionStatus.AI_GENERATED, TransitionCommand.SUBMIT_STUDENT_CONSENT, UserRole.STUDENT, SubmissionStatus.PENDING_REVIEW),
        (SubmissionStatus.PENDING_REVIEW, TransitionCommand.WITHDRAW_TO_DRAFT, UserRole.STUDENT, SubmissionStatus.DRAFT),
        (SubmissionStatus.PENDING_REVIEW, TransitionCommand.ADMIN_APPROVE, UserRole.ADMIN, SubmissionStatus.APPROVED),
        (SubmissionStatus.PENDING_REVIEW, TransitionCommand.ADMIN_REQUEST_REVISION, UserRole.ADMIN, SubmissionStatus.REVISION_REQUESTED),
        (SubmissionStatus.PENDING_REVIEW, TransitionCommand.ADMIN_REJECT, UserRole.ADMIN, SubmissionStatus.REJECTED),
        (SubmissionStatus.REVISION_REQUESTED, TransitionCommand.EDIT_OR_MASK_CONTENT, UserRole.STUDENT, SubmissionStatus.REVISION_REQUESTED),
        (SubmissionStatus.REVISION_REQUESTED, TransitionCommand.SUBMIT_STUDENT_CONSENT, UserRole.STUDENT, SubmissionStatus.PENDING_REVIEW),
        (SubmissionStatus.APPROVED, TransitionCommand.ADMIN_PUBLISH, UserRole.ADMIN, SubmissionStatus.PUBLISHED),
        (SubmissionStatus.APPROVED, TransitionCommand.ADMIN_REQUEST_REVISION, UserRole.ADMIN, SubmissionStatus.REVISION_REQUESTED),
        (SubmissionStatus.PUBLISHED, TransitionCommand.ADMIN_UNPUBLISH, UserRole.ADMIN, SubmissionStatus.UNPUBLISHED),
        (SubmissionStatus.PUBLISHED, TransitionCommand.STUDENT_WITHDRAW_CONSENT, UserRole.STUDENT, SubmissionStatus.UNPUBLISHED),
        (SubmissionStatus.UNPUBLISHED, TransitionCommand.ADMIN_RESTORE_APPROVED, UserRole.ADMIN, SubmissionStatus.APPROVED),
    ],
)
def test_all_valid_transitions_succeed(
    from_status: SubmissionStatus | None,
    command: TransitionCommand,
    role: UserRole,
    expected_to: SubmissionStatus,
) -> None:
    actual = StateMachine.validate_transition(from_status, command, role)
    assert actual == expected_to


@pytest.mark.parametrize(
    "from_status,command,role,expected_status_code,expected_code",
    [
        # Role escalations (403)
        (SubmissionStatus.PENDING_REVIEW, TransitionCommand.ADMIN_APPROVE, UserRole.STUDENT, 403, "FORBIDDEN_ADMIN_REQUIRED"),
        (SubmissionStatus.APPROVED, TransitionCommand.ADMIN_PUBLISH, UserRole.STUDENT, 403, "FORBIDDEN_ADMIN_REQUIRED"),
        (SubmissionStatus.AI_GENERATED, TransitionCommand.EDIT_OR_MASK_CONTENT, UserRole.ADMIN, 403, "ADMIN_CONTENT_EDIT_FORBIDDEN"),
        (SubmissionStatus.AI_GENERATED, TransitionCommand.SUBMIT_STUDENT_CONSENT, UserRole.ADMIN, 403, "ADMIN_CONTENT_EDIT_FORBIDDEN"),
        # Illegal state skips (409)
        (SubmissionStatus.DRAFT, TransitionCommand.SUBMIT_STUDENT_CONSENT, UserRole.STUDENT, 409, "AI_SIMULATION_REQUIRED"),
        (SubmissionStatus.DRAFT, TransitionCommand.ADMIN_APPROVE, UserRole.ADMIN, 409, "STUDENT_CONSENT_SUBMISSION_REQUIRED"),
        (SubmissionStatus.AI_GENERATED, TransitionCommand.ADMIN_PUBLISH, UserRole.ADMIN, 409, "STUDENT_CONSENT_SUBMISSION_REQUIRED"),
        (SubmissionStatus.PENDING_REVIEW, TransitionCommand.ADMIN_PUBLISH, UserRole.ADMIN, 409, "INVALID_STATE_TRANSITION"),
        (SubmissionStatus.PENDING_REVIEW, TransitionCommand.EDIT_OR_MASK_CONTENT, UserRole.STUDENT, 409, "SUBMISSION_LOCKED_FOR_EDIT"),
        (SubmissionStatus.PUBLISHED, TransitionCommand.EDIT_OR_MASK_CONTENT, UserRole.STUDENT, 409, "SUBMISSION_LOCKED_FOR_EDIT"),
        # Terminal REJECTED state (409)
        (SubmissionStatus.REJECTED, TransitionCommand.ADMIN_APPROVE, UserRole.ADMIN, 409, "TERMINAL_REJECTED_STATE"),
        (SubmissionStatus.REJECTED, TransitionCommand.ADMIN_PUBLISH, UserRole.ADMIN, 409, "TERMINAL_REJECTED_STATE"),
        (SubmissionStatus.REJECTED, TransitionCommand.EDIT_OR_MASK_CONTENT, UserRole.STUDENT, 409, "TERMINAL_REJECTED_STATE"),
    ],
)
def test_invalid_transitions_raise_exact_domain_error(
    from_status: SubmissionStatus,
    command: TransitionCommand,
    role: UserRole,
    expected_status_code: int,
    expected_code: str,
) -> None:
    with pytest.raises(DomainError) as exc_info:
        StateMachine.validate_transition(from_status, command, role)
    assert exc_info.value.status_code == expected_status_code
    assert exc_info.value.code == expected_code
