"""Idempotent baseline synthetic data seeder (courses, demo student personas, sample PNGs)."""

from __future__ import annotations

import argparse
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.database import get_session_factory
from app.models.admin_moderation import AdminModeration
from app.models.course import Course
from app.models.generated_content import GeneratedContent
from app.models.privacy_finding import PrivacyFinding
from app.models.project import Project
from app.models.publication_record import PublicationRecord
from app.models.student import Student
from app.models.student_consent import StudentConsent
from app.models.submission import ProjectSubmission
from app.seed.sample_images import ensure_sample_images

SEED_COURSES: tuple[dict[str, object], ...] = (
    {
        "code": "POWER_BI",
        "name": "Power BI & Business Intelligence",
        "category_slug": "power-bi",
        "description": "Chuẩn hóa mô hình dữ liệu Star Schema, DAX và Dashboard điều hành chuyên nghiệp.",
        "badge_code": "BADGE_PBI_BUILDER",
        "badge_name": "Power BI Showcase Builder",
        "display_order": 1,
    },
    {
        "code": "FABRIC",
        "name": "Microsoft Fabric & Modern Data Engineering",
        "category_slug": "microsoft-fabric",
        "description": "Xây dựng kiến trúc Lakehouse Medallion, Spark Notebook và Direct Lake trên Microsoft Fabric.",
        "badge_code": "BADGE_FABRIC_ARCHITECT",
        "badge_name": "Microsoft Fabric Showcase Architect",
        "display_order": 2,
    },
    {
        "code": "AI_COPILOT",
        "name": "AI, Copilot & Automation",
        "category_slug": "ai-copilot",
        "description": "Thiết kế trợ lý Copilot, Prompt Engineering và tự động hóa quy trình nghiệp vụ an toàn.",
        "badge_code": "BADGE_AI_INNOVATOR",
        "badge_name": "AI & Copilot Showcase Innovator",
        "display_order": 3,
    },
    {
        "code": "DATA_ANALYTICS",
        "name": "SQL & Data Analytics Fundamentals",
        "category_slug": "data-analytics",
        "description": "Khai thác dữ liệu bằng SQL, phân khúc khách hàng và phân tích hành vi kinh doanh.",
        "badge_code": "BADGE_DATA_ANALYST",
        "badge_name": "Data Analytics Showcase Practitioner",
        "display_order": 4,
    },
)

SEED_STUDENTS: tuple[dict[str, object], ...] = (
    {
        "persona_key": "student-open-01",
        "full_name": "Nguyễn Minh Anh",
        "email": "minh.anh@demo.datapot.vn",
        "cohort_type": "OPEN",
        "cohort_code": "PBI-K42",
        "job_title": "Business Analyst",
        "company_label": None,
    },
    {
        "persona_key": "student-corp-01",
        "full_name": "Trần Hoàng Nam",
        "email": "hoang.nam@demo.datapot.vn",
        "cohort_type": "CORPORATE",
        "cohort_code": "FAB-DN-08",
        "job_title": "Senior Data Specialist",
        "company_label": "Công ty CP Bán lẻ Sao Việt",
    },
    {
        "persona_key": "student-alumni-01",
        "full_name": "Phạm Gia Huy",
        "email": "gia.huy@demo.datapot.vn",
        "cohort_type": "OPEN",
        "cohort_code": "AIC-K15",
        "job_title": "Operations Analyst",
        "company_label": None,
    },
    {
        "persona_key": "student-alumni-02",
        "full_name": "Đỗ Thảo Vy",
        "email": "thao.vy@demo.datapot.vn",
        "cohort_type": "OPEN",
        "cohort_code": "SQL-K31",
        "job_title": "Junior Data Analyst",
        "company_label": None,
    },
    {
        "persona_key": "student-alumni-03",
        "full_name": "Vũ Quang Minh",
        "email": "quang.minh@demo.datapot.vn",
        "cohort_type": "CORPORATE",
        "cohort_code": "PBI-DN-14",
        "job_title": "BI Developer",
        "company_label": "An Phát Logistics",
    },
)


def seed_baseline(db: Session, *, samples_dir: Path | None = None, reset: bool = False) -> None:
    """Idempotently seed baseline courses, synthetic demo students, and sample PNGs."""
    ensure_sample_images(samples_dir)

    if reset:
        db.execute(delete(PublicationRecord))
        db.execute(delete(AdminModeration))
        db.execute(delete(StudentConsent))
        db.execute(delete(PrivacyFinding))
        db.execute(delete(GeneratedContent))
        db.execute(delete(ProjectSubmission))
        db.execute(delete(Project))
        db.execute(delete(Student))
        db.execute(delete(Course))
        db.flush()

    for course_data in SEED_COURSES:
        existing_course = db.scalar(select(Course).where(Course.code == course_data["code"]))
        if existing_course is None:
            db.add(Course(**course_data))

    for student_data in SEED_STUDENTS:
        existing_student = db.scalar(
            select(Student).where(Student.persona_key == student_data["persona_key"])
        )
        if existing_student is None:
            db.add(Student(**student_data))

    db.commit()


def seed_demo_projects(db: Session, *, samples_dir: Path | None = None) -> int:
    """Idempotently seed 6 curated 100% synthetic demo projects across key workflow states.

    Skipped automatically if any Project already exists so live user edits persist across restarts.
    """
    existing_count = db.scalar(select(Project.id).limit(1))
    if existing_count is not None:
        return 0

    from app.core.enums import (
        AttributionMode,
        CohortType,
        CourseCode,
        DataOrigin,
        MaskMode,
        UserRole,
    )
    from app.core.security import ActorContext
    from app.services.moderation_service import ModerationService
    from app.services.project_service import ProjectService
    from app.services.storage_service import StorageService
    from app.services.submission_service import SubmissionService

    storage = StorageService(storage_dir=samples_dir.parent if samples_dir else None)
    proj_svc = ProjectService(db, storage=storage)
    sub_svc = SubmissionService(db)
    mod_svc = ModerationService(db)

    admin_actor = ActorContext(
        persona_key="admin-mod-01",
        role=UserRole.ADMIN,
        display_name="Lê Thu Hà",
    )

    def _student_actor(persona_key: str) -> ActorContext:
        stu = db.scalar(select(Student).where(Student.persona_key == persona_key))
        assert stu is not None
        return ActorContext(
            persona_key=stu.persona_key,
            role=UserRole.STUDENT,
            display_name=stu.full_name,
            student_id=stu.id,
            cohort_type=CohortType(stu.cohort_type),
            cohort_code=stu.cohort_code,
        )

    open_actor = _student_actor("student-open-01")
    corp_actor = _student_actor("student-corp-01")
    alumni_1 = _student_actor("student-alumni-01")
    alumni_2 = _student_actor("student-alumni-02")

    created_total = 0

    # 1. PUBLISHED (Highlighted) — Open Cohort Power BI Retail Showcase (100% synthetic)
    p1 = proj_svc.create_project(
        actor=open_actor,
        course_code=CourseCode.POWER_BI,
        industry_domain="Retail & E-Commerce",
        tools_tags=["Power BI", "DAX", "Star Schema", "Power Query"],
        data_origin=DataOrigin.SYNTHETIC_PUBLIC,
        attribution_mode=AttributionMode.FULL_PROFILE,
        raw_problem_note=(
            "[Dữ liệu mẫu tổng hợp] Tổng hợp báo cáo doanh số và tồn kho đa cửa hàng "
            "giúp đội ngũ bán lẻ theo dõi hiệu suất theo vùng miền."
        ),
        raw_approach_note=(
            "Chuẩn hóa dữ liệu giả lập bằng Power Query, thiết kế mô hình Star Schema 5 bảng chiều "
            "và xây dựng nhóm hàm DAX Time Intelligence."
        ),
        raw_insights_note=(
            "Nhận diện nhóm sản phẩm luân chuyển chậm ở khu vực miền Trung và đề xuất tối ưu "
            "chu kỳ nhập hàng an toàn."
        ),
    )
    proj_svc.add_screenshot(
        actor=open_actor, project_id=p1.id, sample_key="sample_pbi_retail", is_redacted=True
    )
    assert p1.submission is not None
    sub1, _, _ = sub_svc.run_ai_simulation(actor=open_actor, submission_id=p1.submission.id)
    assert sub1.generated_content is not None
    sub_svc.approve_content_and_submit(
        actor=open_actor,
        submission_id=sub1.id,
        confirmed_ip_ownership=True,
        confirmed_data_sanitized=True,
        confirmed_publish_approval=True,
        approved_attribution_mode=AttributionMode.FULL_PROFILE,
        approved_content_hash=sub1.generated_content.content_hash,
    )
    mod_svc.publish_submission(
        actor=admin_actor,
        submission_id=sub1.id,
        is_highlighted=True,
        approve_and_publish=True,
        note="[Synthetic Demo] Featured Power BI retail showcase.",
    )
    created_total += 1

    # 2. PUBLISHED (Highlighted) — Corporate Cohort Fabric Lakehouse (ANONYMIZED_ORG)
    p2 = proj_svc.create_project(
        actor=corp_actor,
        course_code=CourseCode.FABRIC,
        industry_domain="Supply Chain & Logistics",
        tools_tags=["Microsoft Fabric", "Medallion Architecture", "Direct Lake", "Spark"],
        data_origin=DataOrigin.ANONYMIZED_WORKPLACE,
        attribution_mode=AttributionMode.ANONYMIZED_ORG,
        raw_problem_note=(
            "[Dữ liệu mẫu tổng hợp] Chuẩn hóa dữ liệu giao vận phân mảnh trên nhiều kho hàng "
            "thành nền tảng báo cáo tập trung."
        ),
        raw_approach_note=(
            "Triển khai kiến trúc Medallion Lakehouse (Bronze-Silver-Gold) với Spark Notebook "
            "và kết nối Direct Lake trên Microsoft Fabric."
        ),
        raw_insights_note=(
            "Rút ngắn thời gian tổng hợp dữ liệu vận hành hàng ngày và hỗ trợ phát hiện sớm "
            "điểm nghẽn giao hàng."
        ),
    )
    proj_svc.add_screenshot(
        actor=corp_actor,
        project_id=p2.id,
        sample_key="sample_fabric_lakehouse",
        is_redacted=True,
    )
    assert p2.submission is not None
    sub2, _, _ = sub_svc.run_ai_simulation(actor=corp_actor, submission_id=p2.submission.id)
    assert sub2.generated_content is not None
    sub_svc.approve_content_and_submit(
        actor=corp_actor,
        submission_id=sub2.id,
        confirmed_ip_ownership=True,
        confirmed_data_sanitized=True,
        confirmed_publish_approval=True,
        approved_attribution_mode=AttributionMode.ANONYMIZED_ORG,
        approved_content_hash=sub2.generated_content.content_hash,
    )
    mod_svc.publish_submission(
        actor=admin_actor,
        submission_id=sub2.id,
        is_highlighted=True,
        approve_and_publish=True,
        note="[Synthetic Demo] Featured Corporate Fabric showcase with ANONYMIZED_ORG.",
    )
    created_total += 1

    # 3. PUBLISHED — AI & Copilot Policy Q&A Assistant (100% synthetic)
    p3 = proj_svc.create_project(
        actor=alumni_1,
        course_code=CourseCode.AI_COPILOT,
        industry_domain="HR & People Analytics",
        tools_tags=["Copilot Studio", "Prompt Engineering", "Power Automate"],
        data_origin=DataOrigin.SYNTHETIC_PUBLIC,
        attribution_mode=AttributionMode.FULL_PROFILE,
        raw_problem_note=(
            "[Dữ liệu mẫu tổng hợp] Tự động hóa giải đáp câu hỏi thường gặp về chính sách nội bộ "
            "cho nhân sự mới gia nhập."
        ),
        raw_approach_note=(
            "Thiết kế luồng Copilot Studio kết hợp bộ câu hỏi mẫu có kiểm soát và quy trình "
            "đánh giá độ chính xác câu trả lời."
        ),
        raw_insights_note=(
            "Giúp giảm tải câu hỏi lặp lại cho đội ngũ vận hành và chuẩn hóa nguồn tài liệu hướng dẫn."
        ),
    )
    proj_svc.add_screenshot(
        actor=alumni_1, project_id=p3.id, sample_key="sample_ai_copilot", is_redacted=True
    )
    assert p3.submission is not None
    sub3, _, _ = sub_svc.run_ai_simulation(actor=alumni_1, submission_id=p3.submission.id)
    assert sub3.generated_content is not None
    sub_svc.approve_content_and_submit(
        actor=alumni_1,
        submission_id=sub3.id,
        confirmed_ip_ownership=True,
        confirmed_data_sanitized=True,
        confirmed_publish_approval=True,
        approved_attribution_mode=AttributionMode.FULL_PROFILE,
        approved_content_hash=sub3.generated_content.content_hash,
    )
    mod_svc.publish_submission(
        actor=admin_actor,
        submission_id=sub3.id,
        is_highlighted=True,
        approve_and_publish=True,
        note="[Synthetic Demo] Featured AI & Copilot showcase.",
    )
    created_total += 1

    # 4. PENDING_REVIEW — Ready in Admin Moderation Queue
    p4 = proj_svc.create_project(
        actor=alumni_2,
        course_code=CourseCode.DATA_ANALYTICS,
        industry_domain="Marketing & Sales",
        tools_tags=["SQL", "Python", "Customer Segmentation"],
        data_origin=DataOrigin.SYNTHETIC_PUBLIC,
        attribution_mode=AttributionMode.FULL_PROFILE,
        raw_problem_note=(
            "[Dữ liệu mẫu tổng hợp] Phân nhóm khách hàng bán lẻ bằng mô hình RFM "
            "để tối ưu chiến dịch chăm sóc khách hàng."
        ),
        raw_approach_note=(
            "Sử dụng SQL CTE tính chỉ số Recency, Frequency, Monetary và trực quan hóa "
            "các phân khúc bằng Python."
        ),
        raw_insights_note=(
            "Xác định nhóm khách hàng trung thành có tần suất mua cao và nhóm cần chương trình "
            "kích hoạt quay lại."
        ),
    )
    proj_svc.add_screenshot(
        actor=alumni_2, project_id=p4.id, sample_key="sample_pbi_retail", is_redacted=True
    )
    assert p4.submission is not None
    sub4, _, _ = sub_svc.run_ai_simulation(actor=alumni_2, submission_id=p4.submission.id)
    assert sub4.generated_content is not None
    sub_svc.approve_content_and_submit(
        actor=alumni_2,
        submission_id=sub4.id,
        confirmed_ip_ownership=True,
        confirmed_data_sanitized=True,
        confirmed_publish_approval=True,
        approved_attribution_mode=AttributionMode.FULL_PROFILE,
        approved_content_hash=sub4.generated_content.content_hash,
    )
    created_total += 1

    # 5. REVISION_REQUESTED — Shows pinned moderator feedback on Student Dashboard
    p5 = proj_svc.create_project(
        actor=open_actor,
        course_code=CourseCode.AI_COPILOT,
        industry_domain="General / Education",
        tools_tags=["Copilot Studio", "Prompt Engineering"],
        data_origin=DataOrigin.SYNTHETIC_PUBLIC,
        attribution_mode=AttributionMode.FULL_PROFILE,
        raw_problem_note=(
            "[Dữ liệu mẫu tổng hợp] Tạo trợ lý tổng hợp ghi chú buổi học và gợi ý bài tập thực hành."
        ),
        raw_approach_note=(
            "Xây dựng bộ khung prompt chuẩn hóa đầu ra theo từng chủ đề Power BI và SQL."
        ),
        raw_insights_note=(
            "Hỗ trợ học viên ôn tập nhanh kiến thức cốt lõi sau mỗi buổi học trực tuyến."
        ),
    )
    proj_svc.add_screenshot(
        actor=open_actor, project_id=p5.id, sample_key="sample_ai_copilot", is_redacted=False
    )
    assert p5.submission is not None
    sub5, _, _ = sub_svc.run_ai_simulation(actor=open_actor, submission_id=p5.submission.id)
    assert sub5.generated_content is not None
    sub_svc.approve_content_and_submit(
        actor=open_actor,
        submission_id=sub5.id,
        confirmed_ip_ownership=True,
        confirmed_data_sanitized=True,
        confirmed_publish_approval=True,
        approved_attribution_mode=AttributionMode.FULL_PROFILE,
        approved_content_hash=sub5.generated_content.content_hash,
    )
    mod_svc.request_revision(
        actor=admin_actor,
        submission_id=sub5.id,
        reason_category="NEED_TECHNICAL_DETAIL",
        note="[Góp ý mẫu] Bạn bổ sung thêm 1-2 ví dụ về cách đánh giá chất lượng câu trả lời trước khi gửi duyệt lại nhé.",
    )
    created_total += 1

    # 6. AI_GENERATED (with synthetic PII) — Ready for 1-click Mask All demo
    p6 = proj_svc.create_project(
        actor=corp_actor,
        course_code=CourseCode.POWER_BI,
        industry_domain="Retail & E-Commerce",
        tools_tags=["Power BI", "DAX", "Star Schema"],
        data_origin=DataOrigin.ANONYMIZED_WORKPLACE,
        attribution_mode=AttributionMode.ANONYMIZED_ORG,
        raw_problem_note=(
            "[Dữ liệu mẫu tổng hợp] Theo dõi doanh thu chuỗi cửa hàng Công ty TNHH Sao Việt "
            "thay thế quy trình tổng hợp Excel thủ công."
        ),
        raw_approach_note=(
            "Xây dựng mô hình Star Schema và chuẩn hóa chỉ số trên Power BI với cấu hình "
            "api key: demo-synthetic-key-998877."
        ),
        raw_insights_note=(
            "Tổng doanh thu quý giả lập đạt 48.5 tỷ VNĐ; liên hệ nam.tran@saoviet.vn hoặc "
            "0912345678 để xem báo cáo mẫu."
        ),
    )
    proj_svc.add_screenshot(
        actor=corp_actor,
        project_id=p6.id,
        sample_key="sample_pbi_corp_unmasked",
        is_redacted=False,
    )
    assert p6.submission is not None
    sub_svc.run_ai_simulation(actor=corp_actor, submission_id=p6.submission.id)
    _ = MaskMode  # keep import clean if extended
    created_total += 1

    return created_total


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed synthetic Datapot Showcase baseline data.")
    parser.add_argument("--reset", action="store_true", help="Clear all tables before reseeding.")
    parser.add_argument(
        "--baseline-only",
        action="store_true",
        help="Seed only courses, demo students, and sample PNGs (skip curated demo projects).",
    )
    args = parser.parse_args()

    session = get_session_factory()()
    try:
        seed_baseline(session, reset=args.reset)
        demo_count = 0
        if not args.baseline_only:
            demo_count = seed_demo_projects(session)
        print(
            f"[seed] Baseline courses, demo student personas, sample PNGs, "
            f"and {demo_count} curated synthetic demo project(s) seeded."
        )
    finally:
        session.close()


if __name__ == "__main__":
    main()
