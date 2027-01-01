"""Deterministic domain templates and synthetic entity lexicons for Simulated AI."""

from __future__ import annotations

from dataclasses import dataclass

from app.core.enums import CourseCode


@dataclass(frozen=True)
class CourseTemplate:
    code: str
    display_name: str
    short_label: str
    focus_phrase: str
    architecture_framing: str
    hashtags: tuple[str, ...]


COURSE_TEMPLATES: dict[str, CourseTemplate] = {
    CourseCode.POWER_BI.value: CourseTemplate(
        code=CourseCode.POWER_BI.value,
        display_name="Power BI & Business Intelligence",
        short_label="Power BI",
        focus_phrase="trực quan hóa dữ liệu và chuẩn hóa hệ thống báo cáo điều hành",
        architecture_framing="mô hình hóa dữ liệu và xây dựng chỉ số phân tích trên Power BI",
        hashtags=("#Datapot", "#PowerBI", "#BusinessIntelligence", "#DAX"),
    ),
    CourseCode.FABRIC.value: CourseTemplate(
        code=CourseCode.FABRIC.value,
        display_name="Microsoft Fabric & Modern Data Engineering",
        short_label="Microsoft Fabric",
        focus_phrase="xây dựng luồng dữ liệu hiện đại và kiến trúc Lakehouse đồng nhất",
        architecture_framing="tổ chức pipeline dữ liệu và phân tích tập trung trên Microsoft Fabric",
        hashtags=("#Datapot", "#MicrosoftFabric", "#DataEngineering", "#Lakehouse"),
    ),
    CourseCode.AI_COPILOT.value: CourseTemplate(
        code=CourseCode.AI_COPILOT.value,
        display_name="AI, Copilot & Automation",
        short_label="AI & Copilot",
        focus_phrase="ứng dụng AI và tự động hóa thông minh vào quy trình nghiệp vụ",
        architecture_framing="thiết kế trợ lý Copilot và quy trình tự động hóa có kiểm soát",
        hashtags=("#Datapot", "#AICopilot", "#Automation", "#AppliedAI"),
    ),
    CourseCode.DATA_ANALYTICS.value: CourseTemplate(
        code=CourseCode.DATA_ANALYTICS.value,
        display_name="SQL & Data Analytics Fundamentals",
        short_label="Data Analytics",
        focus_phrase="khai thác dữ liệu có hệ thống để hỗ trợ ra quyết định dựa trên số liệu",
        architecture_framing="xử lý, truy vấn và phân tích dữ liệu đa chiều",
        hashtags=("#Datapot", "#DataAnalytics", "#SQL", "#DataDriven"),
    ),
}

GENERAL_PROJECT_TEMPLATE = CourseTemplate(
    code="GENERAL",
    display_name="Data & Applied Analytics Project",
    short_label="Data Project",
    focus_phrase="giải quyết bài toán dữ liệu thực tiễn và tối ưu hiệu suất vận hành",
    architecture_framing="chuẩn hóa quy trình xử lý dữ liệu và trình bày kết quả trực quan",
    hashtags=("#Datapot", "#DataShowcase", "#Analytics"),
)

INDUSTRY_VI_LABELS: dict[str, str] = {
    "Retail & E-Commerce": "Bán lẻ & Thương mại điện tử",
    "Finance & Banking": "Tài chính & Ngân hàng",
    "Supply Chain & Logistics": "Chuỗi cung ứng & Logistics",
    "HR & People Analytics": "Nhân sự (People Analytics)",
    "Marketing & Sales": "Marketing & Kinh doanh",
    "Manufacturing & Operations": "Sản xuất & Vận hành",
    "General / Education": "Giáo dục & Đa ngành",
}

# Seeded synthetic corporate names used in demo scenarios so privacy scanning
# catches both explicit corporate prefixes and bare seeded company names.
SEEDED_DEMO_COMPANIES: tuple[str, ...] = (
    "Công ty CP Bán lẻ Sao Việt",
    "Công ty TNHH Sao Việt",
    "Sao Việt Retail",
    "Sao Việt",
    "VinaRetail Group",
    "VinaRetail",
    "TechNova VN",
    "An Phát Logistics",
    "Đông Á FinCorp",
    "Mekong Foods JSC",
)


def get_course_template(course_code: CourseCode | str) -> CourseTemplate:
    """Resolve deterministic course template with fallback for general projects."""
    key = course_code.value if isinstance(course_code, CourseCode) else str(course_code).upper()
    return COURSE_TEMPLATES.get(key, GENERAL_PROJECT_TEMPLATE)


def get_industry_vi_label(industry_domain: str) -> str:
    """Map industry domain to clean Vietnamese display label."""
    return INDUSTRY_VI_LABELS.get(industry_domain.strip(), industry_domain.strip() or "Doanh nghiệp")
