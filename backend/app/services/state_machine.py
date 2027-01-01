"""Authoritative Finite-State Machine (FSM) enforcing T01-T15 transition & role guards."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from fastapi import status

from app.core.enums import SubmissionStatus, UserRole
from app.core.errors import DomainError


class TransitionCommand(StrEnum):
    CREATE_PROJECT = "CREATE_PROJECT"  # T01
    UPDATE_RAW_PROJECT = "UPDATE_RAW_PROJECT"  # T02
    SIMULATE_AI = "SIMULATE_AI"  # T03 / T10
    EDIT_OR_MASK_CONTENT = "EDIT_OR_MASK_CONTENT"  # T04 / T10
    SUBMIT_STUDENT_CONSENT = "SUBMIT_STUDENT_CONSENT"  # T05 / T11
    WITHDRAW_TO_DRAFT = "WITHDRAW_TO_DRAFT"  # T06
    ADMIN_APPROVE = "ADMIN_APPROVE"  # T07
    ADMIN_REQUEST_REVISION = "ADMIN_REQUEST_REVISION"  # T08 / T13
    ADMIN_REJECT = "ADMIN_REJECT"  # T09
    ADMIN_PUBLISH = "ADMIN_PUBLISH"  # T12
    ADMIN_UNPUBLISH = "ADMIN_UNPUBLISH"  # T14a
    STUDENT_WITHDRAW_CONSENT = "STUDENT_WITHDRAW_CONSENT"  # T14b
    ADMIN_RESTORE_APPROVED = "ADMIN_RESTORE_APPROVED"  # T15


@dataclass(frozen=True)
class TransitionRule:
    transition_id: str
    from_status: SubmissionStatus | None
    command: TransitionCommand
    allowed_role: UserRole
    to_status: SubmissionStatus


EDITABLE_STATUSES: frozenset[SubmissionStatus] = frozenset(
    {
        SubmissionStatus.DRAFT,
        SubmissionStatus.AI_GENERATED,
        SubmissionStatus.REVISION_REQUESTED,
    }
)

CONTENT_EDITABLE_STATUSES: frozenset[SubmissionStatus] = frozenset(
    {
        SubmissionStatus.AI_GENERATED,
        SubmissionStatus.REVISION_REQUESTED,
    }
)

ADMIN_COMMANDS: frozenset[TransitionCommand] = frozenset(
    {
        TransitionCommand.ADMIN_APPROVE,
        TransitionCommand.ADMIN_REQUEST_REVISION,
        TransitionCommand.ADMIN_REJECT,
        TransitionCommand.ADMIN_PUBLISH,
        TransitionCommand.ADMIN_UNPUBLISH,
        TransitionCommand.ADMIN_RESTORE_APPROVED,
    }
)

STUDENT_COMMANDS: frozenset[TransitionCommand] = frozenset(
    {
        TransitionCommand.CREATE_PROJECT,
        TransitionCommand.UPDATE_RAW_PROJECT,
        TransitionCommand.SIMULATE_AI,
        TransitionCommand.EDIT_OR_MASK_CONTENT,
        TransitionCommand.SUBMIT_STUDENT_CONSENT,
        TransitionCommand.WITHDRAW_TO_DRAFT,
        TransitionCommand.STUDENT_WITHDRAW_CONSENT,
    }
)

_TRANSITION_RULES: tuple[TransitionRule, ...] = (
    TransitionRule("T01", None, TransitionCommand.CREATE_PROJECT, UserRole.STUDENT, SubmissionStatus.DRAFT),
    TransitionRule("T02", SubmissionStatus.DRAFT, TransitionCommand.UPDATE_RAW_PROJECT, UserRole.STUDENT, SubmissionStatus.DRAFT),
    TransitionRule("T02b", SubmissionStatus.AI_GENERATED, TransitionCommand.UPDATE_RAW_PROJECT, UserRole.STUDENT, SubmissionStatus.AI_GENERATED),
    TransitionRule("T02c", SubmissionStatus.REVISION_REQUESTED, TransitionCommand.UPDATE_RAW_PROJECT, UserRole.STUDENT, SubmissionStatus.REVISION_REQUESTED),
    TransitionRule("T03", SubmissionStatus.DRAFT, TransitionCommand.SIMULATE_AI, UserRole.STUDENT, SubmissionStatus.AI_GENERATED),
    TransitionRule("T03b", SubmissionStatus.AI_GENERATED, TransitionCommand.SIMULATE_AI, UserRole.STUDENT, SubmissionStatus.AI_GENERATED),
    TransitionRule("T10a", SubmissionStatus.REVISION_REQUESTED, TransitionCommand.SIMULATE_AI, UserRole.STUDENT, SubmissionStatus.REVISION_REQUESTED),
    TransitionRule("T04", SubmissionStatus.AI_GENERATED, TransitionCommand.EDIT_OR_MASK_CONTENT, UserRole.STUDENT, SubmissionStatus.AI_GENERATED),
    TransitionRule("T10b", SubmissionStatus.REVISION_REQUESTED, TransitionCommand.EDIT_OR_MASK_CONTENT, UserRole.STUDENT, SubmissionStatus.REVISION_REQUESTED),
    TransitionRule("T05", SubmissionStatus.AI_GENERATED, TransitionCommand.SUBMIT_STUDENT_CONSENT, UserRole.STUDENT, SubmissionStatus.PENDING_REVIEW),
    TransitionRule("T11", SubmissionStatus.REVISION_REQUESTED, TransitionCommand.SUBMIT_STUDENT_CONSENT, UserRole.STUDENT, SubmissionStatus.PENDING_REVIEW),
    TransitionRule("T06", SubmissionStatus.PENDING_REVIEW, TransitionCommand.WITHDRAW_TO_DRAFT, UserRole.STUDENT, SubmissionStatus.DRAFT),
    TransitionRule("T07", SubmissionStatus.PENDING_REVIEW, TransitionCommand.ADMIN_APPROVE, UserRole.ADMIN, SubmissionStatus.APPROVED),
    TransitionRule("T08", SubmissionStatus.PENDING_REVIEW, TransitionCommand.ADMIN_REQUEST_REVISION, UserRole.ADMIN, SubmissionStatus.REVISION_REQUESTED),
    TransitionRule("T09", SubmissionStatus.PENDING_REVIEW, TransitionCommand.ADMIN_REJECT, UserRole.ADMIN, SubmissionStatus.REJECTED),
    TransitionRule("T12", SubmissionStatus.APPROVED, TransitionCommand.ADMIN_PUBLISH, UserRole.ADMIN, SubmissionStatus.PUBLISHED),
    TransitionRule("T13", SubmissionStatus.APPROVED, TransitionCommand.ADMIN_REQUEST_REVISION, UserRole.ADMIN, SubmissionStatus.REVISION_REQUESTED),
    TransitionRule("T14a", SubmissionStatus.PUBLISHED, TransitionCommand.ADMIN_UNPUBLISH, UserRole.ADMIN, SubmissionStatus.UNPUBLISHED),
    TransitionRule("T14b", SubmissionStatus.PUBLISHED, TransitionCommand.STUDENT_WITHDRAW_CONSENT, UserRole.STUDENT, SubmissionStatus.UNPUBLISHED),
    TransitionRule("T15", SubmissionStatus.UNPUBLISHED, TransitionCommand.ADMIN_RESTORE_APPROVED, UserRole.ADMIN, SubmissionStatus.APPROVED),
)

_TRANSITION_INDEX: dict[tuple[SubmissionStatus | None, TransitionCommand], TransitionRule] = {
    (rule.from_status, rule.command): rule for rule in _TRANSITION_RULES
}


class StateMachine:
    """Pure, stateless workflow validator enforcing docs/STATE_MACHINE.md."""

    @staticmethod
    def assert_editable(current_status: SubmissionStatus, *, content_only: bool = False) -> None:
        allowed = CONTENT_EDITABLE_STATUSES if content_only else EDITABLE_STATUSES
        if current_status == SubmissionStatus.REJECTED:
            raise DomainError(
                code="TERMINAL_REJECTED_STATE",
                message="Rejected submissions are permanently locked and cannot be modified.",
                status_code=status.HTTP_409_CONFLICT,
                details={"current_status": current_status.value},
            )
        if content_only and current_status == SubmissionStatus.DRAFT:
            raise DomainError(
                code="AI_SIMULATION_REQUIRED",
                message="Run the Simulated AI Engine before editing generated showcase content.",
                status_code=status.HTTP_409_CONFLICT,
                details={"current_status": current_status.value},
            )
        if current_status not in allowed:
            raise DomainError(
                code="SUBMISSION_LOCKED_FOR_EDIT",
                message=f"Submission in state '{current_status.value}' is locked for editing.",
                status_code=status.HTTP_409_CONFLICT,
                details={"current_status": current_status.value},
            )

    @staticmethod
    def validate_transition(
        current_status: SubmissionStatus | None,
        command: TransitionCommand,
        actor_role: UserRole,
    ) -> SubmissionStatus:
        """Validate actor permission and state edge; return target status or raise DomainError."""
        # 1. Role enforcement first (403)
        if command in ADMIN_COMMANDS and actor_role != UserRole.ADMIN:
            raise DomainError(
                code="FORBIDDEN_ADMIN_REQUIRED",
                message="Only an Admin Moderator can execute this workflow transition.",
                status_code=status.HTTP_403_FORBIDDEN,
                details={"command": command.value, "actor_role": actor_role.value},
            )
        if command in STUDENT_COMMANDS and actor_role != UserRole.STUDENT:
            if actor_role == UserRole.ADMIN and command in {
                TransitionCommand.UPDATE_RAW_PROJECT,
                TransitionCommand.EDIT_OR_MASK_CONTENT,
                TransitionCommand.SUBMIT_STUDENT_CONSENT,
            }:
                raise DomainError(
                    code="ADMIN_CONTENT_EDIT_FORBIDDEN",
                    message="Admins cannot directly edit or sign consent for student submissions.",
                    status_code=status.HTTP_403_FORBIDDEN,
                    details={"command": command.value},
                )
            raise DomainError(
                code="FORBIDDEN_STUDENT_REQUIRED",
                message="Only the owning Student can execute this workflow transition.",
                status_code=status.HTTP_403_FORBIDDEN,
                details={"command": command.value, "actor_role": actor_role.value},
            )

        # 2. Terminal REJECTED state check (409)
        if current_status == SubmissionStatus.REJECTED:
            raise DomainError(
                code="TERMINAL_REJECTED_STATE",
                message="Rejected submissions are terminal and cannot transition to any other state.",
                status_code=status.HTTP_409_CONFLICT,
                details={"current_status": current_status.value, "command": command.value},
            )

        # 3. Specific high-signal error codes for known illegal jumps
        if (
            current_status == SubmissionStatus.DRAFT
            and command == TransitionCommand.SUBMIT_STUDENT_CONSENT
        ):
            raise DomainError(
                code="AI_SIMULATION_REQUIRED",
                message="Simulated AI processing and privacy scanning must run before student consent.",
                status_code=status.HTTP_409_CONFLICT,
                details={"current_status": current_status.value, "command": command.value},
            )

        if (
            current_status
            in {
                SubmissionStatus.DRAFT,
                SubmissionStatus.AI_GENERATED,
                SubmissionStatus.REVISION_REQUESTED,
            }
            and command in {TransitionCommand.ADMIN_APPROVE, TransitionCommand.ADMIN_PUBLISH}
        ):
            raise DomainError(
                code="STUDENT_CONSENT_SUBMISSION_REQUIRED",
                message="Cannot approve or publish a submission before the student signs consent and submits for review.",
                status_code=status.HTTP_409_CONFLICT,
                details={"current_status": current_status.value, "command": command.value},
            )

        if command in {
            TransitionCommand.UPDATE_RAW_PROJECT,
            TransitionCommand.EDIT_OR_MASK_CONTENT,
        } and current_status in {
            SubmissionStatus.PENDING_REVIEW,
            SubmissionStatus.APPROVED,
            SubmissionStatus.PUBLISHED,
            SubmissionStatus.UNPUBLISHED,
        }:
            raise DomainError(
                code="SUBMISSION_LOCKED_FOR_EDIT",
                message=f"Submission in state '{current_status.value}' is locked for editing.",
                status_code=status.HTTP_409_CONFLICT,
                details={"current_status": current_status.value, "command": command.value},
            )

        # 4. Canonical transition table lookup
        rule = _TRANSITION_INDEX.get((current_status, command))
        if rule is None:
            raise DomainError(
                code="INVALID_STATE_TRANSITION",
                message=(
                    f"Transition '{command.value}' is not permitted from state "
                    f"'{current_status.value if current_status else 'NONE'}'."
                ),
                status_code=status.HTTP_409_CONFLICT,
                details={
                    "current_status": current_status.value if current_status else None,
                    "command": command.value,
                },
            )

        return rule.to_status
