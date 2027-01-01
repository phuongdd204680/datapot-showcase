export type UserRole = "PUBLIC" | "STUDENT" | "ADMIN";

export type DemoPersonaKey =
  | "public-visitor"
  | "student-open-01"
  | "student-corp-01"
  | "admin-mod-01";

export type CohortType = "OPEN" | "CORPORATE";

export type CourseCode =
  | "POWER_BI"
  | "FABRIC"
  | "AI_COPILOT"
  | "DATA_ANALYTICS";

export type DataOrigin = "SYNTHETIC_PUBLIC" | "ANONYMIZED_WORKPLACE";

export type AttributionMode = "FULL_PROFILE" | "ANONYMIZED_ORG";

export type SubmissionStatus =
  | "DRAFT"
  | "AI_GENERATED"
  | "PENDING_REVIEW"
  | "REVISION_REQUESTED"
  | "APPROVED"
  | "PUBLISHED"
  | "REJECTED"
  | "UNPUBLISHED";

export type PrivacyRiskLevel = "LOW" | "MEDIUM" | "HIGH";

export type PrivacyRuleCode =
  | "PII_EMAIL"
  | "PII_PHONE"
  | "PII_ID"
  | "CORP_NAME"
  | "CORP_FINANCE"
  | "CORP_SECRET";

export type PrivacySeverity = "CRITICAL" | "WARNING";

export type FindingResolutionStatus = "OPEN" | "MASKED" | "REMOVED";

export type QualityBand = "NEEDS_IMPROVEMENT" | "GOOD" | "SHOWCASE_READY";

export interface DemoPersonaOption {
  key: DemoPersonaKey;
  role: UserRole;
  displayName: string;
  shortLabel: string;
  subtitle: string;
  cohortType?: CohortType;
  homePath: string;
}

export interface ErrorDetail {
  code: string;
  message: string;
  request_id: string;
  details: Record<string, unknown> | unknown[];
}

export interface ErrorEnvelope {
  error: ErrorDetail;
}

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
  environment: string;
}

export interface DatabaseHealthResponse {
  status: string;
  database: string;
}

export interface ScreenshotDTO {
  id: string;
  filename: string;
  url: string;
  is_redacted: boolean;
  caption: string;
}

export interface ProjectCreateRequest {
  course_code: CourseCode;
  industry_domain: string;
  tools_tags: string[];
  data_origin: DataOrigin;
  attribution_mode?: AttributionMode | null;
  raw_problem_note: string;
  raw_approach_note: string;
  raw_insights_note: string;
}

export interface ProjectUpdateRequest {
  course_code?: CourseCode;
  industry_domain?: string;
  tools_tags?: string[];
  data_origin?: DataOrigin;
  attribution_mode?: AttributionMode;
  raw_problem_note?: string;
  raw_approach_note?: string;
  raw_insights_note?: string;
}

export interface ProjectCreateResponse {
  project_id: string;
  submission_id: string;
  slug: string;
  course_code: CourseCode;
  cohort_type: CohortType;
  attribution_mode: AttributionMode;
  status: SubmissionStatus;
  screenshots: ScreenshotDTO[];
  created_at: string;
}

export interface ProjectSummaryItem {
  project_id: string;
  submission_id: string;
  slug: string;
  course_code: CourseCode;
  course_name: string;
  industry_domain: string;
  tools_tags: string[];
  selected_title: string | null;
  status: SubmissionStatus;
  privacy_risk_level: PrivacyRiskLevel;
  quality_score: number;
  revision_number: number;
  latest_feedback: string | null;
  public_slug: string | null;
  updated_at: string;
}

export interface MyProjectsResponse {
  total: number;
  items: ProjectSummaryItem[];
}

export interface ImageUploadResponse {
  image: ScreenshotDTO;
  total_screenshots: number;
}

export interface ImageDeleteResponse {
  deleted_image_id: string;
  total_screenshots: number;
}

export interface SimulationMetadataDTO {
  simulation: boolean;
  engine: string;
  version: string;
}

export interface GeneratedContentDTO {
  title_candidates: string[];
  selected_title: string;
  executive_summary: string;
  challenge_section: string;
  solution_section: string;
  insights_section: string;
  social_caption: string;
  content_hash: string;
  engine_version: string;
  is_student_edited: boolean;
}

export interface PrivacyFindingDTO {
  id: string;
  field_name: string;
  rule_code: PrivacyRuleCode;
  severity: PrivacySeverity;
  matched_excerpt: string;
  replacement_token: string;
  char_start: number;
  char_end: number;
  resolution_status: FindingResolutionStatus;
}

export interface PrivacyReportDTO {
  privacy_risk_level: PrivacyRiskLevel;
  open_critical_count: number;
  open_warning_count: number;
  can_submit_consent: boolean;
  findings: PrivacyFindingDTO[];
}

export interface QualityCriterionDTO {
  key: string;
  label: string;
  score: number;
  max_score: number;
  explanation: string;
}

export interface QualityEvaluationDTO {
  quality_score: number;
  quality_band: QualityBand;
  quality_breakdown: Record<string, number>;
  criteria_details: QualityCriterionDTO[];
  improvement_recommendations: string[];
}

export interface SimulateAIResponse {
  submission_id: string;
  status: SubmissionStatus;
  engine_version: string;
  simulation_metadata: SimulationMetadataDTO;
  generated_content: GeneratedContentDTO;
  privacy_report: PrivacyReportDTO;
  quality_evaluation: QualityEvaluationDTO;
}

export interface PrivacyScanResponse {
  submission_id: string;
  simulation_metadata: SimulationMetadataDTO;
  privacy_report: PrivacyReportDTO;
  quality_evaluation: QualityEvaluationDTO;
}

export interface PrivacyMaskResponse {
  submission_id: string;
  masked_count: number;
  content_hash: string;
  simulation_metadata: SimulationMetadataDTO;
  generated_content: GeneratedContentDTO;
  privacy_report: PrivacyReportDTO;
  quality_evaluation: QualityEvaluationDTO;
}

export interface ContentUpdateRequest {
  selected_title?: string;
  executive_summary?: string;
  challenge_section?: string;
  solution_section?: string;
  insights_section?: string;
  social_caption?: string;
}

export interface ConsentSubmitRequest {
  confirmed_ip_ownership: boolean;
  confirmed_data_sanitized: boolean;
  confirmed_publish_approval: boolean;
  approved_attribution_mode: AttributionMode;
  approved_content_hash: string;
}

export interface ConsentReceiptDTO {
  consent_id: string;
  consent_version: number;
  approved_attribution_mode: AttributionMode;
  approved_content_hash: string;
  is_active: boolean;
  consented_at: string;
  withdrawn_at: string | null;
  withdrawal_reason: string | null;
}

export interface ConsentSubmitResponse {
  submission_id: string;
  status: SubmissionStatus;
  consent_receipt: ConsentReceiptDTO;
}

export interface WithdrawResponse {
  submission_id: string;
  status: SubmissionStatus;
}

export interface ModerationAuditEventDTO {
  id: string;
  actor_persona_key: string;
  actor_name: string;
  actor_role: string;
  action: string;
  from_status: string | null;
  to_status: string;
  reason_category: string | null;
  note: string | null;
  created_at: string;
}

export interface PublicationSummaryDTO {
  publication_id: string;
  public_slug: string;
  is_active: boolean;
  is_highlighted: boolean;
  badge_code: string;
  published_by: string;
  published_at: string;
  unpublished_at: string | null;
  unpublish_reason: string | null;
}

export interface SubmissionFullDetailResponse {
  project_id: string;
  submission_id: string;
  slug: string;
  course_code: CourseCode;
  course_name: string;
  student_id: string;
  student_name: string;
  cohort_type: CohortType;
  cohort_code: string;
  industry_domain: string;
  tools_tags: string[];
  data_origin: DataOrigin;
  attribution_mode: AttributionMode;
  raw_problem_note: string;
  raw_approach_note: string;
  raw_insights_note: string;
  screenshots: ScreenshotDTO[];
  status: SubmissionStatus;
  revision_number: number;
  latest_feedback: string | null;
  submitted_at: string | null;
  reviewed_at: string | null;
  created_at: string;
  updated_at: string;
  simulation_metadata: SimulationMetadataDTO | null;
  generated_content: GeneratedContentDTO | null;
  privacy_report: PrivacyReportDTO | null;
  quality_evaluation: QualityEvaluationDTO | null;
  active_consent: ConsentReceiptDTO | null;
  consent_history: ConsentReceiptDTO[];
  moderation_history: ModerationAuditEventDTO[];
  publication: PublicationSummaryDTO | null;
}

export interface ModerationQueueItemDTO {
  submission_id: string;
  project_id: string;
  selected_title: string | null;
  student_name: string;
  cohort_type: CohortType;
  cohort_code: string;
  course_code: CourseCode;
  privacy_risk_level: PrivacyRiskLevel;
  quality_score: number;
  status: SubmissionStatus;
  consent_version: number | null;
  is_highlighted: boolean;
  submitted_at: string | null;
  updated_at: string;
}

export interface ModerationQueueResponse {
  total: number;
  items: ModerationQueueItemDTO[];
}

export interface AdminApproveResponse {
  submission_id: string;
  status: SubmissionStatus;
  moderation_event_id: string;
  reviewed_at: string;
}

export interface AdminRevisionResponse {
  submission_id: string;
  status: SubmissionStatus;
  revision_number: number;
  latest_feedback: string;
}

export interface AdminRejectResponse {
  submission_id: string;
  status: SubmissionStatus;
  latest_feedback: string;
  reviewed_at: string;
}

export interface PublishedRecordDTO {
  publication_id: string;
  public_slug: string;
  is_highlighted: boolean;
  badge_code: string;
  published_at: string;
}

export interface AdminPublishResponse {
  submission_id: string;
  status: SubmissionStatus;
  publication: PublishedRecordDTO;
  reward_issued_now: boolean;
  student_total_points: number;
}

export interface HighlightToggleResponse {
  submission_id: string;
  public_slug: string;
  is_highlighted: boolean;
}

export interface GlobalModerationHistoryItemDTO {
  id: string;
  submission_id: string;
  project_slug: string;
  selected_title: string | null;
  actor_persona_key: string;
  actor_name: string;
  actor_role: string;
  action: string;
  from_status: string | null;
  to_status: string;
  reason_category: string | null;
  note: string | null;
  created_at: string;
}

export interface GlobalModerationHistoryResponse {
  total: number;
  items: GlobalModerationHistoryItemDTO[];
}

export interface PublicAuthorDisplayDTO {
  display_name: string;
  subtitle: string;
  attribution_mode: AttributionMode;
  badge_code: string;
  badge_name: string;
}

export interface PublicCourseDTO {
  code: CourseCode;
  name: string;
  category_slug: string;
  description: string | null;
  badge_code: string;
  badge_name: string;
  published_count: number;
}

export interface PublicProjectCardDTO {
  public_slug: string;
  title: string;
  executive_summary: string;
  course_code: CourseCode;
  course_name: string;
  industry_domain: string;
  tools_tags: string[];
  thumbnail_url: string | null;
  author_display: PublicAuthorDisplayDTO;
  is_highlighted: boolean;
  published_at: string;
}

export interface PublicGallerySearchResponse {
  total: number;
  page: number;
  page_size: number;
  items: PublicProjectCardDTO[];
}

export interface PublicProjectDetailDTO {
  public_slug: string;
  title: string;
  executive_summary: string;
  challenge_section: string;
  solution_section: string;
  insights_section: string;
  social_caption: string;
  course_code: CourseCode;
  course_name: string;
  industry_domain: string;
  tools_tags: string[];
  screenshots: ScreenshotDTO[];
  author_display: PublicAuthorDisplayDTO;
  is_highlighted: boolean;
  published_at: string;
}

export interface EarnedBadgeDTO {
  badge_code: string;
  badge_name: string;
  earned_at: string;
}

export interface StudentStatsResponse {
  student_name: string;
  cohort_type: CohortType;
  total_submissions: number;
  action_required_count: number;
  published_count: number;
  showcase_points: number;
  next_reward_tier_points: number;
  earned_badges: EarnedBadgeDTO[];
}

export interface AdminStatsResponse {
  overview_kpis: {
    pending_review_count: number;
    approved_ready_count: number;
    revision_requested_count: number;
    published_count: number;
    high_privacy_risk_open_count: number;
  };
  funnel_by_status: Record<string, number>;
  published_by_course: Array<{
    course_code: CourseCode;
    course_name: string;
    published_count: number;
  }>;
  governance_metrics: {
    approval_rate_percent: number;
    average_published_quality_score: number;
    total_sensitive_findings_masked: number;
  };
}
