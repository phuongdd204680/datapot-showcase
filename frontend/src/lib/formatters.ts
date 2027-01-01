import type { CourseCode, PrivacyRiskLevel, SubmissionStatus } from "@/lib/types";

export const SUBMISSION_STATUS_LABELS: Record<SubmissionStatus, string> = {
  DRAFT: "Draft",
  AI_GENERATED: "AI Draft Ready",
  PENDING_REVIEW: "Pending Review",
  REVISION_REQUESTED: "Needs Revision",
  APPROVED: "Approved",
  PUBLISHED: "Published",
  REJECTED: "Rejected",
  UNPUBLISHED: "Unpublished",
};

export const PRIVACY_RISK_LABELS: Record<PrivacyRiskLevel, string> = {
  LOW: "Low Risk",
  MEDIUM: "Medium Risk",
  HIGH: "High Risk",
};

export const COURSE_LABELS: Record<CourseCode, string> = {
  POWER_BI: "Power BI",
  FABRIC: "Microsoft Fabric",
  AI_COPILOT: "AI & Copilot",
  DATA_ANALYTICS: "Data Analytics",
};

export function formatIsoDate(isoDate: string): string {
  const parsed = new Date(isoDate);
  if (Number.isNaN(parsed.getTime())) {
    return isoDate;
  }
  return new Intl.DateTimeFormat("vi-VN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  }).format(parsed);
}

export function formatQualityBand(score: number): string {
  if (score >= 80) return "Showcase Ready";
  if (score >= 60) return "Good";
  return "Needs Detail";
}
