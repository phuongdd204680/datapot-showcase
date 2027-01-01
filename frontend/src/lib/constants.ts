import type { CourseCode } from "@/lib/types";

export interface CourseOption {
  code: CourseCode;
  name: string;
  shortName: string;
  description: string;
  pillClass: string;
}

export const COURSE_OPTIONS: readonly CourseOption[] = [
  {
    code: "POWER_BI",
    name: "Power BI & Business Intelligence",
    shortName: "Power BI",
    description: "Star Schema, Power Query, DAX & Executive Dashboards",
    pillClass: "border-blue-200 bg-blue-50 text-blue-700",
  },
  {
    code: "FABRIC",
    name: "Microsoft Fabric & Modern Data Engineering",
    shortName: "Microsoft Fabric",
    description: "Medallion Lakehouse, Spark Notebooks & Direct Lake",
    pillClass: "border-indigo-200 bg-indigo-50 text-indigo-700",
  },
  {
    code: "AI_COPILOT",
    name: "AI, Copilot & Automation",
    shortName: "AI & Copilot",
    description: "Copilot Studio, Prompt Engineering & Safe Automation",
    pillClass: "border-violet-200 bg-violet-50 text-violet-700",
  },
  {
    code: "DATA_ANALYTICS",
    name: "SQL & Data Analytics Fundamentals",
    shortName: "Data Analytics",
    description: "SQL Modeling, Customer RFM & Business Analytics",
    pillClass: "border-sky-200 bg-sky-50 text-sky-700",
  },
] as const;

export const INDUSTRY_DOMAINS: readonly string[] = [
  "Retail & E-Commerce",
  "Finance & Banking",
  "Supply Chain & Logistics",
  "HR & People Analytics",
  "Marketing & Sales",
  "Manufacturing & Operations",
  "General / Education",
] as const;

export const TOOL_TAG_PRESETS: readonly string[] = [
  "Power BI",
  "DAX",
  "Star Schema",
  "Power Query",
  "Microsoft Fabric",
  "Medallion Architecture",
  "Direct Lake",
  "Spark",
  "Copilot Studio",
  "Prompt Engineering",
  "Power Automate",
  "SQL",
  "Python",
  "RFM Segmentation",
] as const;

export const SAMPLE_SCREENSHOT_OPTIONS: readonly {
  key: string;
  label: string;
  description: string;
  hasDemoSensitiveBanner?: boolean;
}[] = [
  {
    key: "sample_pbi_retail",
    label: "Power BI Retail Dashboard",
    description: "Clean synthetic Star Schema executive dashboard",
  },
  {
    key: "sample_pbi_corp_unmasked",
    label: "Corporate Sample (Unmasked)",
    description: "Includes synthetic company header for testing Canvas redaction",
    hasDemoSensitiveBanner: true,
  },
  {
    key: "sample_fabric_lakehouse",
    label: "Fabric Lakehouse Monitor",
    description: "Synthetic Medallion Bronze/Silver/Gold architecture view",
  },
  {
    key: "sample_ai_copilot",
    label: "AI & Copilot Assistant",
    description: "Synthetic internal policy Q&A evaluation dashboard",
  },
] as const;

export const REVISION_REASON_OPTIONS: readonly { value: string; label: string }[] = [
  { value: "VISUAL_REDACTION_NEEDED", label: "Visual Screenshot Masking Needed" },
  { value: "TEXT_PRIVACY_CONCERN", label: "Corporate / PII Anonymization Needed" },
  { value: "NEED_TECHNICAL_DETAIL", label: "Clarify Technical / Business Insight" },
  { value: "EDITORIAL_CLARITY", label: "Editorial Structure & Formatting" },
] as const;

export const REJECTION_REASON_OPTIONS: readonly { value: string; label: string }[] = [
  { value: "POLICY_OR_CONFIDENTIALITY", label: "Policy / Confidentiality Violation" },
  { value: "LOW_QUALITY_OR_OFF_TOPIC", label: "Off-Topic / Insufficient Analytics Scope" },
  { value: "NON_ORIGINAL_WORK", label: "Non-Original or Unverified Content" },
] as const;

export const QUICK_REVISION_TEMPLATES: readonly { label: string; text: string }[] = [
  {
    label: "Che số liệu/logo trên ảnh",
    text: "Bạn vui lòng dùng công cụ che ảnh (Mask / Blur) để làm mờ logo công ty và số liệu gốc ở góc trên ảnh Dashboard rồi xác nhận gửi lại nhé.",
  },
  {
    label: "Bổ sung kỹ thuật & insight",
    text: "Bài viết có bố cục tốt, tuy nhiên bạn hãy bổ sung rõ hơn mô hình dữ liệu (ví dụ Star Schema / hàm DAX) và 1-2 phát hiện chính mang lại giá trị cho người dùng cuối.",
  },
  {
    label: "Ẩn danh thông tin doanh nghiệp",
    text: "Vui lòng kiểm tra lại văn bản để ẩn toàn bộ tên công ty và con số doanh thu nội bộ sang dạng mô tả chuẩn hóa trước khi xuất bản.",
  },
] as const;

export function getCoursePillClass(code: CourseCode): string {
  return (
    COURSE_OPTIONS.find((item) => item.code === code)?.pillClass ??
    "border-slate-200 bg-slate-100 text-slate-700"
  );
}
