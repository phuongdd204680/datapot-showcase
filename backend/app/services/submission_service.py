"""Domain service for AI simulation, privacy scanning/masking, editing, consent & withdrawal."""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy.orm import Session

from app.core.enums import (
    AttributionMode,
    CohortType,
    CourseCode,
    DataOrigin,
    FindingResolutionStatus,
    MaskMode,
    ModerationAction,
    PrivacyRuleCode,
    PrivacySeverity,
    RegenerateMode,
    SubmissionStatus,
)
from app.core.errors import DomainError
from app.core.security import ActorContext, verify_owner_or_admin, verify_strict_owner
from app.models.admin_moderation import AdminModeration
from app.models.generated_content import GeneratedContent
from app.models.privacy_finding import PrivacyFinding
from app.models.student_consent import StudentConsent
from app.models.submission import ProjectSubmission
from app.repositories.submission_repo import SubmissionRepository
from app.services.hashing import compute_content_hash
from app.services.project_service import sanitize_plain_text
from app.services.state_machine import StateMachine, TransitionCommand
from app.simulator.engine import SIMULATION_METADATA, SimulatedAIEngine
from app.simulator.types import (
    PrivacyFindingCandidate,
    PrivacyScanResult,
    QualityEvaluation,
    SimulationInput,
)

logger = logging.getLogger("app.services.submission")


class SubmissionService:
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

    def _content_fields(self, gc: GeneratedContent) -> dict[str, str]:
        return {
            "selected_title": gc.selected_title,
            "executive_summary": gc.executive_summary,
            "challenge_section": gc.challenge_section,
            "solution_section": gc.solution_section,
            "insights_section": gc.insights_section,
            "social_caption": gc.social_caption,
        }

    def _recompute_hash(self, submission: ProjectSubmission, gc: GeneratedContent) -> str:
        return compute_content_hash(
            selected_title=gc.selected_title,
            executive_summary=gc.executive_summary,
            challenge_section=gc.challenge_section,
            solution_section=gc.solution_section,
            insights_section=gc.insights_section,
            social_caption=gc.social_caption,
            screenshot_filenames=[
                item["filename"] for item in (submission.project.screenshots or [])
            ],
            attribution_mode=submission.project.attribution_mode,
        )

    def _sync_findings_and_metrics(
        self,
        submission: ProjectSubmission,
        privacy_scan: PrivacyScanResult,
        quality_eval: QualityEvaluation,
        *,
        preserve_masked_history: bool = True,
    ) -> list[PrivacyFinding]:
        """Persist fresh OPEN findings while optionally retaining resolved MASKED records."""
        for existing in list(submission.privacy_findings):
            if not preserve_masked_history or existing.resolution_status == FindingResolutionStatus.OPEN.value:
                self.db.delete(existing)
        self.db.flush()

        created_open: list[PrivacyFinding] = []
        for cand in privacy_scan.findings:
            row = PrivacyFinding(
                submission_id=submission.id,
                field_name=cand.field_name,
                rule_code=cand.rule_code.value,
                severity=cand.severity.value,
                matched_excerpt=cand.matched_excerpt,
                replacement_token=cand.replacement_token,
                char_start=cand.char_start,
                char_end=cand.char_end,
                resolution_status=FindingResolutionStatus.OPEN.value,
            )
            submission.privacy_findings.append(row)
            created_open.append(row)

        submission.privacy_risk_level = privacy_scan.privacy_risk_level.value
        submission.quality_score = quality_eval.quality_score
        submission.quality_breakdown = quality_eval.quality_breakdown
        submission.improvement_recommendations = list(quality_eval.improvement_recommendations)
        submission.updated_at = datetime.now(UTC)
        self.db.flush()
        return created_open

    def get_submission_detail(
        self, *, actor: ActorContext, submission_id: uuid.UUID
    ) -> tuple[ProjectSubmission, QualityEvaluation | None]:
        """Retrieve submission state, generated content, findings, and quality breakdown."""
        submission = self._get_submission_or_404(submission_id)
        verify_owner_or_admin(actor, submission.student_id)

        quality_eval: QualityEvaluation | None = None
        if submission.generated_content is not None:
            screenshots = submission.project.screenshots or []
            _, quality_eval = self.simulator.scan_and_score(
                fields=self._content_fields(submission.generated_content),
                tools_tags=submission.project.tools_tags or [],
                cohort_type=CohortType(submission.student.cohort_type),
                data_origin=DataOrigin(submission.project.data_origin),
                screenshot_count=len(screenshots),
                has_redacted_screenshot=any(bool(s.get("is_redacted")) for s in screenshots),
            )
        return submission, quality_eval

    def run_ai_simulation(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        regenerate_mode: RegenerateMode = RegenerateMode.FULL,
    ) -> tuple[ProjectSubmission, PrivacyScanResult, QualityEvaluation]:
        """T03 / T10: Execute deterministic offline Simulated AI Engine and persist results."""
        submission = self._get_submission_or_404(submission_id)
        verify_strict_owner(actor, submission.student_id)

        from_status = SubmissionStatus(submission.status)
        target_status = StateMachine.validate_transition(
            from_status, TransitionCommand.SIMULATE_AI, actor.role
        )

        project = submission.project
        # Validate minimum input preconditions per STATE_MACHINE.md T03
        missing_notes = [
            name
            for name, val in (
                ("raw_problem_note", project.raw_problem_note),
                ("raw_approach_note", project.raw_approach_note),
                ("raw_insights_note", project.raw_insights_note),
            )
            if len((val or "").strip()) < 20
        ]
        if missing_notes:
            raise DomainError(
                code="VALIDATION_ERROR",
                message="All three guided project note fields must contain at least 20 characters before running AI simulation.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                details={"incomplete_fields": missing_notes},
            )

        screenshots = project.screenshots or []
        if len(screenshots) < 1:
            raise DomainError(
                code="VALIDATION_ERROR",
                message="Attach at least 1 static screenshot (or demo sample) before running AI simulation.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                details={"screenshot_count": 0},
            )

        sim_input = SimulationInput(
            course_code=CourseCode(project.course.code),
            industry_domain=project.industry_domain,
            tools_tags=tuple(project.tools_tags or []),
            cohort_type=CohortType(submission.student.cohort_type),
            data_origin=DataOrigin(project.data_origin),
            raw_problem_note=project.raw_problem_note,
            raw_approach_note=project.raw_approach_note,
            raw_insights_note=project.raw_insights_note,
            screenshot_count=len(screenshots),
            has_redacted_screenshot=any(bool(s.get("is_redacted")) for s in screenshots),
        )

        sim_result = self.simulator.run_full_simulation(sim_input)
        draft = sim_result.generated_draft

        gc = submission.generated_content
        if gc is None:
            gc = GeneratedContent(
                submission_id=submission.id,
                title_candidates=list(draft.title_candidates),
                selected_title=draft.selected_title,
                executive_summary=draft.executive_summary,
                challenge_section=draft.challenge_section,
                solution_section=draft.solution_section,
                insights_section=draft.insights_section,
                social_caption=draft.social_caption,
                content_hash="",
                engine_version=f"{SIMULATION_METADATA.engine}-{SIMULATION_METADATA.version}",
                is_student_edited=False,
            )
            self.db.add(gc)
            self.db.flush()
            submission.generated_content = gc
        elif regenerate_mode == RegenerateMode.TITLES_ONLY:
            gc.title_candidates = list(draft.title_candidates)
            gc.updated_at = datetime.now(UTC)
        else:
            gc.title_candidates = list(draft.title_candidates)
            gc.selected_title = draft.selected_title
            gc.executive_summary = draft.executive_summary
            gc.challenge_section = draft.challenge_section
            gc.solution_section = draft.solution_section
            gc.insights_section = draft.insights_section
            gc.social_caption = draft.social_caption
            gc.engine_version = f"{SIMULATION_METADATA.engine}-{SIMULATION_METADATA.version}"
            gc.is_student_edited = False
            gc.generated_at = datetime.now(UTC)
            gc.updated_at = datetime.now(UTC)

        gc.content_hash = self._recompute_hash(submission, gc)
        privacy_scan, quality_eval = self.simulator.scan_and_score(
            fields=self._content_fields(gc),
            tools_tags=project.tools_tags or [],
            cohort_type=CohortType(submission.student.cohort_type),
            data_origin=DataOrigin(project.data_origin),
            screenshot_count=len(screenshots),
            has_redacted_screenshot=any(bool(s.get("is_redacted")) for s in screenshots),
        )

        self._sync_findings_and_metrics(
            submission, privacy_scan, quality_eval, preserve_masked_history=False
        )
        submission.status = target_status.value

        audit = AdminModeration(
            submission_id=submission.id,
            actor_persona_key=actor.persona_key,
            actor_name=actor.display_name,
            actor_role=actor.role.value,
            action=ModerationAction.RUN_AI.value,
            from_status=from_status.value,
            to_status=target_status.value,
            note=(
                f"Executed rule-based simulator v{SIMULATION_METADATA.version} "
                f"(risk={privacy_scan.privacy_risk_level.value}, score={quality_eval.quality_score})."
            ),
        )
        self.db.add(audit)
        self.db.commit()

        logger.info(
            "Simulated AI pipeline completed",
            extra={
                "event": "submission.transition",
                "submission_id": str(submission.id),
                "from_status": from_status.value,
                "to_status": target_status.value,
                "critical_count": privacy_scan.open_critical_count,
                "warning_count": privacy_scan.open_warning_count,
                "quality_score": quality_eval.quality_score,
            },
        )
        reloaded = self._get_submission_or_404(submission.id)
        return reloaded, privacy_scan, quality_eval

    def update_generated_content(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        selected_title: str | None = None,
        executive_summary: str | None = None,
        challenge_section: str | None = None,
        solution_section: str | None = None,
        insights_section: str | None = None,
        social_caption: str | None = None,
    ) -> tuple[ProjectSubmission, PrivacyScanResult, QualityEvaluation]:
        """T04 / T10: Student edits generated showcase text, recomputing hash, scan, and score."""
        submission = self._get_submission_or_404(submission_id)
        verify_strict_owner(actor, submission.student_id)

        current_status = SubmissionStatus(submission.status)
        StateMachine.validate_transition(
            current_status, TransitionCommand.EDIT_OR_MASK_CONTENT, actor.role
        )

        gc = submission.generated_content
        if gc is None:
            raise DomainError(
                code="AI_SIMULATION_REQUIRED",
                message="Run Simulated AI before editing generated content.",
                status_code=status.HTTP_409_CONFLICT,
            )

        if selected_title is not None:
            gc.selected_title = sanitize_plain_text(selected_title)
        if executive_summary is not None:
            gc.executive_summary = sanitize_plain_text(executive_summary)
        if challenge_section is not None:
            gc.challenge_section = sanitize_plain_text(challenge_section)
        if solution_section is not None:
            gc.solution_section = sanitize_plain_text(solution_section)
        if insights_section is not None:
            gc.insights_section = sanitize_plain_text(insights_section)
        if social_caption is not None:
            gc.social_caption = sanitize_plain_text(social_caption)

        gc.is_student_edited = True
        gc.updated_at = datetime.now(UTC)
        gc.content_hash = self._recompute_hash(submission, gc)

        screenshots = submission.project.screenshots or []
        privacy_scan, quality_eval = self.simulator.scan_and_score(
            fields=self._content_fields(gc),
            tools_tags=submission.project.tools_tags or [],
            cohort_type=CohortType(submission.student.cohort_type),
            data_origin=DataOrigin(submission.project.data_origin),
            screenshot_count=len(screenshots),
            has_redacted_screenshot=any(bool(s.get("is_redacted")) for s in screenshots),
        )
        self._sync_findings_and_metrics(
            submission, privacy_scan, quality_eval, preserve_masked_history=True
        )
        self.db.commit()

        reloaded = self._get_submission_or_404(submission.id)
        return reloaded, privacy_scan, quality_eval

    def scan_privacy(
        self, *, actor: ActorContext, submission_id: uuid.UUID
    ) -> tuple[ProjectSubmission, PrivacyScanResult, QualityEvaluation]:
        """On-demand deterministic privacy scan & quality score refresh (Owner or Admin)."""
        submission = self._get_submission_or_404(submission_id)
        verify_owner_or_admin(actor, submission.student_id)

        gc = submission.generated_content
        if gc is None:
            raise DomainError(
                code="AI_SIMULATION_REQUIRED",
                message="Run Simulated AI before running a privacy scan on generated content.",
                status_code=status.HTTP_409_CONFLICT,
            )

        screenshots = submission.project.screenshots or []
        privacy_scan, quality_eval = self.simulator.scan_and_score(
            fields=self._content_fields(gc),
            tools_tags=submission.project.tools_tags or [],
            cohort_type=CohortType(submission.student.cohort_type),
            data_origin=DataOrigin(submission.project.data_origin),
            screenshot_count=len(screenshots),
            has_redacted_screenshot=any(bool(s.get("is_redacted")) for s in screenshots),
        )
        # Only persist refreshed findings if submission is still editable
        if SubmissionStatus(submission.status) in {
            SubmissionStatus.AI_GENERATED,
            SubmissionStatus.REVISION_REQUESTED,
        }:
            self._sync_findings_and_metrics(
                submission, privacy_scan, quality_eval, preserve_masked_history=True
            )
            self.db.commit()

        reloaded = self._get_submission_or_404(submission.id)
        return reloaded, privacy_scan, quality_eval

    def mask_privacy_findings(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        mode: MaskMode,
        finding_ids: list[uuid.UUID],
    ) -> tuple[ProjectSubmission, int, PrivacyScanResult, QualityEvaluation]:
        """Mask detected findings on generated_content while preserving raw notes untouched."""
        submission = self._get_submission_or_404(submission_id)
        verify_strict_owner(actor, submission.student_id)

        current_status = SubmissionStatus(submission.status)
        StateMachine.validate_transition(
            current_status, TransitionCommand.EDIT_OR_MASK_CONTENT, actor.role
        )

        gc = submission.generated_content
        if gc is None:
            raise DomainError(
                code="AI_SIMULATION_REQUIRED",
                message="Run Simulated AI before masking findings.",
                status_code=status.HTTP_409_CONFLICT,
            )

        open_rows = [
            f
            for f in submission.privacy_findings
            if f.resolution_status == FindingResolutionStatus.OPEN.value
        ]
        if mode == MaskMode.SELECTED:
            target_id_set = set(finding_ids)
            targets = [f for f in open_rows if f.id in target_id_set]
        else:
            targets = open_rows

        candidates = [
            PrivacyFindingCandidate(
                field_name=row.field_name,
                rule_code=PrivacyRuleCode(row.rule_code),
                severity=PrivacySeverity(row.severity),
                matched_excerpt=row.matched_excerpt,
                replacement_token=row.replacement_token,
                char_start=row.char_start,
                char_end=row.char_end,
            )
            for row in targets
        ]

        masking_result = self.simulator.apply_masking(self._content_fields(gc), candidates)
        masked = masking_result.masked_fields

        gc.selected_title = masked["selected_title"]
        gc.executive_summary = masked["executive_summary"]
        gc.challenge_section = masked["challenge_section"]
        gc.solution_section = masked["solution_section"]
        gc.insights_section = masked["insights_section"]
        gc.social_caption = masked["social_caption"]
        gc.is_student_edited = True
        gc.updated_at = datetime.now(UTC)
        gc.content_hash = self._recompute_hash(submission, gc)

        now = datetime.now(UTC)
        for row in targets:
            row.resolution_status = FindingResolutionStatus.MASKED.value
            excerpt = row.matched_excerpt or ""
            if len(excerpt) > 4:
                row.matched_excerpt = f"{excerpt[:2]}***{excerpt[-2:]}"
            else:
                row.matched_excerpt = "[REDACTED]"
            row.resolved_at = now
        self.db.flush()

        screenshots = submission.project.screenshots or []
        privacy_scan, quality_eval = self.simulator.scan_and_score(
            fields=self._content_fields(gc),
            tools_tags=submission.project.tools_tags or [],
            cohort_type=CohortType(submission.student.cohort_type),
            data_origin=DataOrigin(submission.project.data_origin),
            screenshot_count=len(screenshots),
            has_redacted_screenshot=any(bool(s.get("is_redacted")) for s in screenshots),
        )
        self._sync_findings_and_metrics(
            submission, privacy_scan, quality_eval, preserve_masked_history=True
        )
        self.db.commit()

        logger.info(
            "Sensitive findings masked",
            extra={
                "event": "privacy.mask",
                "submission_id": str(submission.id),
                "masked_count": masking_result.masked_count,
                "remaining_critical": privacy_scan.open_critical_count,
            },
        )
        reloaded = self._get_submission_or_404(submission.id)
        return reloaded, masking_result.masked_count, privacy_scan, quality_eval

    def approve_content_and_submit(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        confirmed_ip_ownership: bool,
        confirmed_data_sanitized: bool,
        confirmed_publish_approval: bool,
        approved_attribution_mode: AttributionMode,
        approved_content_hash: str,
    ) -> tuple[ProjectSubmission, StudentConsent]:
        """T05 / T11: Verify 0 CRITICAL findings, matching hash, and 3 consent flags -> PENDING_REVIEW."""
        submission = self._get_submission_or_404(submission_id)
        verify_strict_owner(actor, submission.student_id)

        from_status = SubmissionStatus(submission.status)
        target_status = StateMachine.validate_transition(
            from_status, TransitionCommand.SUBMIT_STUDENT_CONSENT, actor.role
        )

        gc = submission.generated_content
        if gc is None:
            raise DomainError(
                code="AI_SIMULATION_REQUIRED",
                message="Simulated AI content must exist before submitting consent.",
                status_code=status.HTTP_409_CONFLICT,
            )

        screenshots = submission.project.screenshots or []
        if len(screenshots) < 1:
            raise DomainError(
                code="VALIDATION_ERROR",
                message="At least 1 sanitized screenshot is required before submitting for review.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        if not (confirmed_ip_ownership and confirmed_data_sanitized and confirmed_publish_approval):
            raise DomainError(
                code="INVALID_OR_STALE_STUDENT_CONSENT",
                message="All three student consent confirmations must be checked.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        # Fresh live scan to ensure no CRITICAL sensitive spans were introduced
        privacy_scan, quality_eval = self.simulator.scan_and_score(
            fields=self._content_fields(gc),
            tools_tags=submission.project.tools_tags or [],
            cohort_type=CohortType(submission.student.cohort_type),
            data_origin=DataOrigin(submission.project.data_origin),
            screenshot_count=len(screenshots),
            has_redacted_screenshot=any(bool(s.get("is_redacted")) for s in screenshots),
        )
        if privacy_scan.open_critical_count > 0:
            open_crit_ids = [
                str(f.id)
                for f in submission.privacy_findings
                if f.resolution_status == FindingResolutionStatus.OPEN.value
                and f.severity == PrivacySeverity.CRITICAL.value
            ]
            raise DomainError(
                code="UNRESOLVED_CRITICAL_PRIVACY_FINDINGS",
                message="Cannot submit student consent while CRITICAL privacy findings remain open.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                details={
                    "open_critical_count": privacy_scan.open_critical_count,
                    "finding_ids": open_crit_ids,
                },
            )

        # Update attribution if student finalized choice at consent time and compare hash
        submission.project.attribution_mode = approved_attribution_mode.value
        expected_hash = self._recompute_hash(submission, gc)
        gc.content_hash = expected_hash

        if approved_content_hash.strip() != expected_hash:
            raise DomainError(
                code="INVALID_OR_STALE_STUDENT_CONSENT",
                message="Content hash does not match the latest saved draft. Please review and confirm again.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                details={"expected_content_hash": expected_hash},
            )

        # Deactivate any prior active consent before inserting new version
        existing_active = self.repo.get_active_consent(submission.id)
        if existing_active is not None:
            existing_active.is_active = False
            self.db.flush()

        next_version = self.repo.get_max_consent_version(submission.id) + 1
        now = datetime.now(UTC)
        consent = StudentConsent(
            submission_id=submission.id,
            student_id=submission.student_id,
            consent_version=next_version,
            confirmed_ip_ownership=True,
            confirmed_data_sanitized=True,
            confirmed_publish_approval=True,
            approved_attribution_mode=approved_attribution_mode.value,
            approved_content_hash=expected_hash,
            is_active=True,
            consented_at=now,
        )
        self.db.add(consent)

        submission.status = target_status.value
        submission.submitted_at = now
        submission.privacy_risk_level = privacy_scan.privacy_risk_level.value
        submission.quality_score = quality_eval.quality_score
        submission.quality_breakdown = quality_eval.quality_breakdown
        submission.improvement_recommendations = list(quality_eval.improvement_recommendations)
        submission.updated_at = now

        audit = AdminModeration(
            submission_id=submission.id,
            actor_persona_key=actor.persona_key,
            actor_name=actor.display_name,
            actor_role=actor.role.value,
            action=ModerationAction.SUBMIT_CONSENT.value,
            from_status=from_status.value,
            to_status=target_status.value,
            note=f"Student signed publishing consent v{next_version} ({approved_attribution_mode.value}).",
        )
        self.db.add(audit)
        self.db.commit()

        logger.info(
            "Student signed consent and submitted for moderation",
            extra={
                "event": "submission.transition",
                "submission_id": str(submission.id),
                "from_status": from_status.value,
                "to_status": target_status.value,
                "consent_version": next_version,
            },
        )
        reloaded = self._get_submission_or_404(submission.id)
        return reloaded, consent

    def withdraw_submission(
        self,
        *,
        actor: ActorContext,
        submission_id: uuid.UUID,
        reason: str | None = None,
    ) -> ProjectSubmission:
        """T06 (PENDING_REVIEW -> DRAFT) or T14b (PUBLISHED -> UNPUBLISHED revoking consent)."""
        submission = self._get_submission_or_404(submission_id)
        verify_strict_owner(actor, submission.student_id)

        from_status = SubmissionStatus(submission.status)
        now = datetime.now(UTC)
        clean_reason = sanitize_plain_text(reason or "") or "Student withdrew submission."

        if from_status == SubmissionStatus.PENDING_REVIEW:
            target_status = StateMachine.validate_transition(
                from_status, TransitionCommand.WITHDRAW_TO_DRAFT, actor.role
            )
            active_consent = self.repo.get_active_consent(submission.id)
            if active_consent is not None:
                active_consent.is_active = False

            submission.status = target_status.value
            submission.updated_at = now
            action = ModerationAction.WITHDRAW_TO_DRAFT
        elif from_status == SubmissionStatus.PUBLISHED:
            target_status = StateMachine.validate_transition(
                from_status, TransitionCommand.STUDENT_WITHDRAW_CONSENT, actor.role
            )
            active_consent = self.repo.get_active_consent(submission.id)
            if active_consent is not None:
                active_consent.is_active = False
                active_consent.withdrawn_at = now
                active_consent.withdrawal_reason = clean_reason

            if submission.publication_record is not None:
                submission.publication_record.is_active = False
                submission.publication_record.unpublished_at = now
                submission.publication_record.unpublish_reason = clean_reason
                submission.publication_record.updated_at = now

            submission.status = target_status.value
            submission.updated_at = now
            action = ModerationAction.UNPUBLISH
        else:
            raise DomainError(
                code="INVALID_STATE_TRANSITION",
                message=f"Cannot withdraw a submission in state '{from_status.value}'.",
                status_code=status.HTTP_409_CONFLICT,
                details={"current_status": from_status.value},
            )

        audit = AdminModeration(
            submission_id=submission.id,
            actor_persona_key=actor.persona_key,
            actor_name=actor.display_name,
            actor_role=actor.role.value,
            action=action.value,
            from_status=from_status.value,
            to_status=target_status.value,
            note=clean_reason,
        )
        self.db.add(audit)
        self.db.commit()

        logger.info(
            "Student withdrew submission",
            extra={
                "event": "submission.transition",
                "submission_id": str(submission.id),
                "from_status": from_status.value,
                "to_status": target_status.value,
            },
        )
        return self._get_submission_or_404(submission.id)
