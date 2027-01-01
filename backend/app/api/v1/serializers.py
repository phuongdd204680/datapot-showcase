"""Shared ORM-to-DTO serializers used by thin API routers."""

from __future__ import annotations

from app.core.enums import (
    AttributionMode,
    CohortType,
    CourseCode,
    DataOrigin,
    FindingResolutionStatus,
    PrivacyRiskLevel,
    PrivacyRuleCode,
    PrivacySeverity,
    QualityBand,
    SubmissionStatus,
)
from app.models.generated_content import GeneratedContent
from app.models.privacy_finding import PrivacyFinding
from app.models.student_consent import StudentConsent
from app.models.submission import ProjectSubmission
from app.schemas.project import ScreenshotDTO
from app.schemas.simulator import (
    GeneratedContentDTO,
    PrivacyFindingDTO,
    PrivacyReportDTO,
    QualityCriterionDTO,
    QualityEvaluationDTO,
    SimulationMetadataDTO,
)
from app.schemas.submission import (
    ConsentReceiptDTO,
    ModerationAuditEventDTO,
    PublicationSummaryDTO,
    SubmissionFullDetailResponse,
)
from app.simulator.engine import SIMULATION_METADATA
from app.simulator.types import QualityEvaluation


def build_simulation_metadata_dto() -> SimulationMetadataDTO:
    return SimulationMetadataDTO(
        simulation=SIMULATION_METADATA.simulation,
        engine=SIMULATION_METADATA.engine,
        version=SIMULATION_METADATA.version,
    )


def serialize_generated_content(gc: GeneratedContent) -> GeneratedContentDTO:
    return GeneratedContentDTO(
        title_candidates=list(gc.title_candidates or []),
        selected_title=gc.selected_title,
        executive_summary=gc.executive_summary,
        challenge_section=gc.challenge_section,
        solution_section=gc.solution_section,
        insights_section=gc.insights_section,
        social_caption=gc.social_caption,
        content_hash=gc.content_hash,
        engine_version=gc.engine_version,
        is_student_edited=gc.is_student_edited,
    )


def serialize_privacy_report(
    submission: ProjectSubmission,
    *,
    include_resolved: bool = False,
) -> PrivacyReportDTO:
    all_rows: list[PrivacyFinding] = list(submission.privacy_findings or [])
    open_rows = [
        f for f in all_rows if f.resolution_status == FindingResolutionStatus.OPEN.value
    ]
    open_crit = sum(1 for f in open_rows if f.severity == PrivacySeverity.CRITICAL.value)
    open_warn = sum(1 for f in open_rows if f.severity == PrivacySeverity.WARNING.value)
    visible_rows = all_rows if include_resolved else open_rows

    return PrivacyReportDTO(
        privacy_risk_level=PrivacyRiskLevel(submission.privacy_risk_level),
        open_critical_count=open_crit,
        open_warning_count=open_warn,
        can_submit_consent=(open_crit == 0),
        findings=[
            PrivacyFindingDTO(
                id=f.id,
                field_name=f.field_name,
                rule_code=PrivacyRuleCode(f.rule_code),
                severity=PrivacySeverity(f.severity),
                matched_excerpt=f.matched_excerpt,
                replacement_token=f.replacement_token,
                char_start=f.char_start,
                char_end=f.char_end,
                resolution_status=FindingResolutionStatus(f.resolution_status),
            )
            for f in visible_rows
        ],
    )


def serialize_quality_evaluation(
    submission: ProjectSubmission,
    quality_eval: QualityEvaluation | None = None,
) -> QualityEvaluationDTO:
    if quality_eval is not None:
        return QualityEvaluationDTO(
            quality_score=quality_eval.quality_score,
            quality_band=quality_eval.quality_band,
            quality_breakdown=dict(quality_eval.quality_breakdown),
            criteria_details=[
                QualityCriterionDTO(
                    key=c.key,
                    label=c.label,
                    score=c.score,
                    max_score=c.max_score,
                    explanation=c.explanation,
                )
                for c in quality_eval.criteria_details
            ],
            improvement_recommendations=list(quality_eval.improvement_recommendations),
        )

    score = submission.quality_score
    band = (
        QualityBand.SHOWCASE_READY
        if score >= 80
        else QualityBand.GOOD
        if score >= 60
        else QualityBand.NEEDS_IMPROVEMENT
    )
    return QualityEvaluationDTO(
        quality_score=score,
        quality_band=band,
        quality_breakdown=dict(submission.quality_breakdown or {}),
        criteria_details=[],
        improvement_recommendations=list(submission.improvement_recommendations or []),
    )


def serialize_consent(consent: StudentConsent) -> ConsentReceiptDTO:
    return ConsentReceiptDTO(
        consent_id=consent.id,
        consent_version=consent.consent_version,
        approved_attribution_mode=AttributionMode(consent.approved_attribution_mode),
        approved_content_hash=consent.approved_content_hash,
        is_active=consent.is_active,
        consented_at=consent.consented_at,
        withdrawn_at=consent.withdrawn_at,
        withdrawal_reason=consent.withdrawal_reason,
    )


def serialize_submission_full(
    submission: ProjectSubmission,
    *,
    quality_eval: QualityEvaluation | None = None,
    include_resolved_findings: bool = True,
) -> SubmissionFullDetailResponse:
    project = submission.project
    course = project.course
    student = submission.student
    gc = submission.generated_content

    consents = list(submission.consents or [])
    active_consent = next((c for c in consents if c.is_active), None)
    pub = submission.publication_record

    return SubmissionFullDetailResponse(
        project_id=project.id,
        submission_id=submission.id,
        slug=project.slug,
        course_code=CourseCode(course.code),
        course_name=course.name,
        student_id=student.id,
        student_name=student.full_name,
        cohort_type=CohortType(student.cohort_type),
        cohort_code=student.cohort_code,
        industry_domain=project.industry_domain,
        tools_tags=list(project.tools_tags or []),
        data_origin=DataOrigin(project.data_origin),
        attribution_mode=AttributionMode(project.attribution_mode),
        raw_problem_note=project.raw_problem_note,
        raw_approach_note=project.raw_approach_note,
        raw_insights_note=project.raw_insights_note,
        screenshots=[ScreenshotDTO(**item) for item in (project.screenshots or [])],
        status=SubmissionStatus(submission.status),
        revision_number=submission.revision_number,
        latest_feedback=submission.latest_feedback,
        submitted_at=submission.submitted_at,
        reviewed_at=submission.reviewed_at,
        created_at=submission.created_at,
        updated_at=submission.updated_at,
        simulation_metadata=build_simulation_metadata_dto() if gc is not None else None,
        generated_content=serialize_generated_content(gc) if gc is not None else None,
        privacy_report=serialize_privacy_report(
            submission, include_resolved=include_resolved_findings
        )
        if gc is not None
        else None,
        quality_evaluation=serialize_quality_evaluation(submission, quality_eval)
        if gc is not None
        else None,
        active_consent=serialize_consent(active_consent) if active_consent is not None else None,
        consent_history=[serialize_consent(c) for c in consents],
        moderation_history=[
            ModerationAuditEventDTO(
                id=m.id,
                actor_persona_key=m.actor_persona_key,
                actor_name=m.actor_name,
                actor_role=m.actor_role,
                action=m.action,
                from_status=m.from_status,
                to_status=m.to_status,
                reason_category=m.reason_category,
                note=m.note,
                created_at=m.created_at,
            )
            for m in (submission.moderations or [])
        ],
        publication=PublicationSummaryDTO(
            publication_id=pub.id,
            public_slug=pub.public_slug,
            is_active=pub.is_active,
            is_highlighted=pub.is_highlighted,
            badge_code=pub.badge_code,
            published_by=pub.published_by,
            published_at=pub.published_at,
            unpublished_at=pub.unpublished_at,
            unpublish_reason=pub.unpublish_reason,
        )
        if pub is not None
        else None,
    )
