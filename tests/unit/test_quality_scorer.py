"""Unit tests for explainable 0-100 Quality Scoring and improvement recommendations."""

from __future__ import annotations

from app.core.enums import CohortType, DataOrigin, QualityBand
from app.simulator import evaluate_quality, scan_sections


def test_weak_unmasked_submission_scores_low_with_targeted_suggestions() -> None:
    fields = {
        "selected_title": "Báo cáo thử",
        "executive_summary": "Tóm tắt ngắn.",
        "challenge_section": "Liên hệ test@company.vn để xem chi tiết.",
        "solution_section": "Dùng Excel.",
        "insights_section": "Có kết quả.",
    }
    privacy_scan = scan_sections(
        fields,
        cohort_type=CohortType.OPEN,
        data_origin=DataOrigin.SYNTHETIC_PUBLIC,
    )
    quality = evaluate_quality(
        selected_title=fields["selected_title"],
        executive_summary=fields["executive_summary"],
        challenge_section=fields["challenge_section"],
        solution_section=fields["solution_section"],
        insights_section=fields["insights_section"],
        tools_tags=("Excel",),
        screenshot_count=0,
        has_redacted_screenshot=False,
        privacy_scan=privacy_scan,
    )

    assert quality.quality_score < 60
    assert quality.quality_band == QualityBand.NEEDS_IMPROVEMENT
    assert quality.quality_breakdown["privacy_readiness"] == 0
    assert len(quality.criteria_details) == 5
    assert sum(c.score for c in quality.criteria_details) == quality.quality_score
    assert len(quality.improvement_recommendations) >= 3


def test_complete_sanitized_submission_achieves_showcase_ready_score() -> None:
    fields = {
        "selected_title": "Chuẩn hóa Báo cáo Chuỗi Bán lẻ với Star Schema & DAX trên Power BI",
        "executive_summary": (
            "Dự án ứng dụng Power BI, Power Query, Star Schema và DAX nhằm tự động hóa "
            "báo cáo điều hành doanh thu và tồn kho trong lĩnh vực bán lẻ."
        ),
        "challenge_section": (
            "Bối cảnh & bài toán: Trước khi triển khai giải pháp, đội vận hành phải ghép nhiều tệp "
            "Excel thủ công hàng tuần để theo dõi mục tiêu doanh thu và tồn kho giữa các cửa hàng."
        ),
        "solution_section": (
            "Giải pháp kỹ thuật: Áp dụng Power Query để làm sạch dữ liệu tự động, thiết kế mô hình "
            "Star Schema với bảng Fact và các bảng Dimension chuẩn, kết hợp hàm DAX Time Intelligence "
            "và Power BI Dashboard phân tầng."
        ),
        "insights_section": (
            "Giá trị mang lại & phát hiện chính: Dashboard giúp phát hiện nhanh nhóm hàng tồn kho cao "
            "tại khu vực miền Trung, hỗ trợ cải thiện quyết định điều phối nhập hàng và tiết kiệm thời gian báo cáo."
        ),
    }
    privacy_scan = scan_sections(
        fields,
        cohort_type=CohortType.OPEN,
        data_origin=DataOrigin.SYNTHETIC_PUBLIC,
    )
    quality = evaluate_quality(
        selected_title=fields["selected_title"],
        executive_summary=fields["executive_summary"],
        challenge_section=fields["challenge_section"],
        solution_section=fields["solution_section"],
        insights_section=fields["insights_section"],
        tools_tags=("Power BI", "Power Query", "Star Schema", "DAX"),
        screenshot_count=2,
        has_redacted_screenshot=True,
        privacy_scan=privacy_scan,
    )

    assert quality.quality_score >= 90
    assert quality.quality_band == QualityBand.SHOWCASE_READY
    assert quality.quality_breakdown["privacy_readiness"] == 15
    assert quality.quality_breakdown["visual_completeness"] == 20
    assert all(c.explanation for c in quality.criteria_details)
