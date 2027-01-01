"""Domain service for Student and Admin KPI/funnel analytics."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.core.enums import FindingResolutionStatus, PrivacyRiskLevel, SubmissionStatus
from app.core.security import ActorContext
from app.models.course import Course
from app.models.privacy_finding import PrivacyFinding
from app.models.project import Project
from app.models.publication_record import PublicationRecord
from app.models.student import Student
from app.models.submission import ProjectSubmission


class StatsService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_student_stats(self, actor: ActorContext) -> dict[str, object]:
        assert actor.student_id is not None
        student = self.db.get(Student, actor.student_id)
        assert student is not None

        submissions = list(
            self.db.scalars(
                select(ProjectSubmission)
                .where(ProjectSubmission.student_id == student.id)
                .options(
                    joinedload(ProjectSubmission.project).joinedload(Project.course),
                    joinedload(ProjectSubmission.publication_record),
                )
            )
            .unique()
            .all()
        )

        action_required_states = {
            SubmissionStatus.DRAFT.value,
            SubmissionStatus.AI_GENERATED.value,
            SubmissionStatus.REVISION_REQUESTED.value,
        }
        action_required_count = sum(1 for s in submissions if s.status in action_required_states)
        published_count = sum(
            1 for s in submissions if s.status == SubmissionStatus.PUBLISHED.value
        )

        earned_badges_map: dict[str, dict[str, object]] = {}
        for sub in submissions:
            if sub.project.reward_granted and sub.publication_record is not None:
                course = sub.project.course
                if course.badge_code not in earned_badges_map:
                    earned_badges_map[course.badge_code] = {
                        "badge_code": course.badge_code,
                        "badge_name": course.badge_name,
                        "earned_at": sub.publication_record.published_at,
                    }

        next_tier = ((student.showcase_points // 300) + 1) * 300

        return {
            "student_name": student.full_name,
            "cohort_type": student.cohort_type,
            "total_submissions": len(submissions),
            "action_required_count": action_required_count,
            "published_count": published_count,
            "showcase_points": student.showcase_points,
            "next_reward_tier_points": next_tier,
            "earned_badges": list(earned_badges_map.values()),
        }

    def get_admin_stats(self) -> dict[str, object]:
        funnel: dict[str, int] = {status_item.value: 0 for status_item in SubmissionStatus}
        status_rows = self.db.execute(
            select(ProjectSubmission.status, func.count(ProjectSubmission.id)).group_by(
                ProjectSubmission.status
            )
        ).all()
        for st_val, cnt in status_rows:
            if st_val in funnel:
                funnel[st_val] = int(cnt)

        high_risk_open = int(
            self.db.scalar(
                select(func.count(ProjectSubmission.id)).where(
                    ProjectSubmission.status.in_(
                        [
                            SubmissionStatus.AI_GENERATED.value,
                            SubmissionStatus.PENDING_REVIEW.value,
                            SubmissionStatus.REVISION_REQUESTED.value,
                        ]
                    ),
                    ProjectSubmission.privacy_risk_level == PrivacyRiskLevel.HIGH.value,
                )
            )
            or 0
        )

        courses = list(
            self.db.scalars(
                select(Course).where(Course.is_active.is_(True)).order_by(Course.display_order)
            ).all()
        )
        pub_counts_rows = self.db.execute(
            select(Project.course_id, func.count(PublicationRecord.id))
            .join(PublicationRecord, PublicationRecord.project_id == Project.id)
            .join(ProjectSubmission, PublicationRecord.submission_id == ProjectSubmission.id)
            .where(
                ProjectSubmission.status == SubmissionStatus.PUBLISHED.value,
                PublicationRecord.is_active.is_(True),
            )
            .group_by(Project.course_id)
        ).all()
        pub_count_by_course = {row[0]: int(row[1]) for row in pub_counts_rows}

        published_by_course = [
            {
                "course_code": c.code,
                "course_name": c.name,
                "published_count": pub_count_by_course.get(c.id, 0),
            }
            for c in courses
        ]

        approved_or_published = (
            funnel[SubmissionStatus.APPROVED.value]
            + funnel[SubmissionStatus.PUBLISHED.value]
            + funnel[SubmissionStatus.UNPUBLISHED.value]
        )
        decided_total = approved_or_published + funnel[SubmissionStatus.REJECTED.value]
        approval_rate = (
            round((approved_or_published / decided_total) * 100.0, 1) if decided_total > 0 else 0.0
        )

        avg_quality_raw = self.db.scalar(
            select(func.avg(ProjectSubmission.quality_score)).where(
                ProjectSubmission.status == SubmissionStatus.PUBLISHED.value
            )
        )
        avg_quality = round(float(avg_quality_raw), 1) if avg_quality_raw is not None else 0.0

        masked_total = int(
            self.db.scalar(
                select(func.count(PrivacyFinding.id)).where(
                    PrivacyFinding.resolution_status == FindingResolutionStatus.MASKED.value
                )
            )
            or 0
        )

        return {
            "overview_kpis": {
                "pending_review_count": funnel[SubmissionStatus.PENDING_REVIEW.value],
                "approved_ready_count": funnel[SubmissionStatus.APPROVED.value],
                "revision_requested_count": funnel[SubmissionStatus.REVISION_REQUESTED.value],
                "published_count": funnel[SubmissionStatus.PUBLISHED.value],
                "high_privacy_risk_open_count": high_risk_open,
            },
            "funnel_by_status": funnel,
            "published_by_course": published_by_course,
            "governance_metrics": {
                "approval_rate_percent": approval_rate,
                "average_published_quality_score": avg_quality,
                "total_sensitive_findings_masked": masked_total,
            },
        }
