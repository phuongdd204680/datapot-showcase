import type {
  AdminApproveResponse,
  AdminPublishResponse,
  AdminRejectResponse,
  AdminRevisionResponse,
  AdminStatsResponse,
  ConsentSubmitRequest,
  ConsentSubmitResponse,
  ContentUpdateRequest,
  DatabaseHealthResponse,
  DemoPersonaKey,
  ErrorEnvelope,
  GlobalModerationHistoryResponse,
  HealthResponse,
  HighlightToggleResponse,
  ImageDeleteResponse,
  ImageUploadResponse,
  ModerationQueueResponse,
  MyProjectsResponse,
  PrivacyMaskResponse,
  PrivacyScanResponse,
  ProjectCreateRequest,
  ProjectCreateResponse,
  ProjectUpdateRequest,
  PublicCourseDTO,
  PublicGallerySearchResponse,
  PublicProjectCardDTO,
  PublicProjectDetailDTO,
  SimulateAIResponse,
  StudentStatsResponse,
  SubmissionFullDetailResponse,
  WithdrawResponse,
} from "@/lib/types";

const DEFAULT_PUBLIC_API_URL = "http://localhost:8000/api/v1";

function normalizeApiBaseUrl(rawUrl: string): string {
  const trimmed = rawUrl.trim().replace(/\/+$/, "");
  if (!trimmed) return DEFAULT_PUBLIC_API_URL;
  return trimmed.endsWith("/api/v1") ? trimmed : `${trimmed}/api/v1`;
}

export function getApiBaseUrl(): string {
  const publicUrl =
    process.env.NEXT_PUBLIC_API_URL || process.env.NEXT_PUBLIC_API_BASE_URL;
  if (typeof window === "undefined") {
    return normalizeApiBaseUrl(
      process.env.INTERNAL_API_URL || publicUrl || DEFAULT_PUBLIC_API_URL
    );
  }
  return normalizeApiBaseUrl(publicUrl || DEFAULT_PUBLIC_API_URL);
}

export function resolveAssetUrl(
  relativeOrAbsUrl: string | null | undefined,
  persona?: DemoPersonaKey
): string {
  if (!relativeOrAbsUrl) return "";
  if (
    relativeOrAbsUrl.startsWith("http://") ||
    relativeOrAbsUrl.startsWith("https://") ||
    relativeOrAbsUrl.startsWith("data:") ||
    relativeOrAbsUrl.startsWith("blob:")
  ) {
    return relativeOrAbsUrl;
  }
  const base = getApiBaseUrl().replace(/\/api\/v1\/?$/, "");
  const normalized = relativeOrAbsUrl.startsWith("/")
    ? relativeOrAbsUrl
    : `/${relativeOrAbsUrl}`;
  const full = `${base}${normalized}`;
  if (persona && persona !== "public-visitor") {
    const sep = full.includes("?") ? "&" : "?";
    return `${full}${sep}persona=${encodeURIComponent(persona)}`;
  }
  return full;
}

export class ApiClientError extends Error {
  public readonly status: number;
  public readonly code: string;
  public readonly requestId: string;
  public readonly details: Record<string, unknown> | unknown[];

  constructor(params: {
    status: number;
    code: string;
    message: string;
    requestId: string;
    details?: Record<string, unknown> | unknown[];
  }) {
    super(params.message);
    this.name = "ApiClientError";
    this.status = params.status;
    this.code = params.code;
    this.requestId = params.requestId;
    this.details = params.details ?? {};
  }
}

export interface ApiFetchOptions extends Omit<RequestInit, "headers"> {
  persona?: DemoPersonaKey;
  headers?: Record<string, string>;
}

function isErrorEnvelope(value: unknown): value is ErrorEnvelope {
  if (typeof value !== "object" || value === null || !("error" in value)) {
    return false;
  }
  const err = (value as { error: unknown }).error;
  return (
    typeof err === "object" &&
    err !== null &&
    "code" in err &&
    "message" in err
  );
}

export async function apiFetch<T>(
  path: string,
  options: ApiFetchOptions = {}
): Promise<T> {
  const { persona, headers = {}, ...rest } = options;
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  const url = `${getApiBaseUrl().replace(/\/+$/, "")}${normalizedPath}`;

  const mergedHeaders: Record<string, string> = {
    Accept: "application/json",
    ...headers,
  };

  if (persona) {
    mergedHeaders["X-Demo-Persona"] = persona;
  }

  if (rest.body && !(rest.body instanceof FormData) && !mergedHeaders["Content-Type"]) {
    mergedHeaders["Content-Type"] = "application/json";
  }

  const response = await fetch(url, {
    ...rest,
    headers: mergedHeaders,
    cache: "no-store",
  });

  if (response.status === 204) {
    return undefined as T;
  }

  const requestId = response.headers.get("X-Request-ID") ?? "-";
  const contentType = response.headers.get("content-type") ?? "";
  const isJson = contentType.includes("application/json");
  const payload: unknown = isJson ? await response.json() : await response.text();

  if (!response.ok) {
    if (isErrorEnvelope(payload)) {
      throw new ApiClientError({
        status: response.status,
        code: payload.error.code,
        message: payload.error.message,
        requestId: payload.error.request_id || requestId,
        details: payload.error.details,
      });
    }
    throw new ApiClientError({
      status: response.status,
      code: `HTTP_${response.status}`,
      message:
        typeof payload === "string" && payload.trim().length > 0
          ? payload
          : `Request failed with status ${response.status}`,
      requestId,
    });
  }

  return payload as T;
}

export function getErrorMessage(err: unknown, fallback = "Đã xảy ra lỗi không mong muốn."): string {
  if (err instanceof ApiClientError) {
    return err.message;
  }
  if (err instanceof Error && err.message) {
    return err.message;
  }
  return fallback;
}

// Health
export const fetchHealth = (persona?: DemoPersonaKey): Promise<HealthResponse> =>
  apiFetch<HealthResponse>("/health", { persona });

export const fetchDatabaseHealth = (persona?: DemoPersonaKey): Promise<DatabaseHealthResponse> =>
  apiFetch<DatabaseHealthResponse>("/health/db", { persona });

// Student Portal APIs
export const fetchStudentStats = (persona: DemoPersonaKey): Promise<StudentStatsResponse> =>
  apiFetch<StudentStatsResponse>("/stats/student", { persona });

export const fetchMyProjects = (persona: DemoPersonaKey): Promise<MyProjectsResponse> =>
  apiFetch<MyProjectsResponse>("/projects/mine", { persona });

export const createProject = (
  persona: DemoPersonaKey,
  payload: ProjectCreateRequest
): Promise<ProjectCreateResponse> =>
  apiFetch<ProjectCreateResponse>("/projects", {
    method: "POST",
    persona,
    body: JSON.stringify(payload),
  });

export const updateProject = (
  persona: DemoPersonaKey,
  projectId: string,
  payload: ProjectUpdateRequest
): Promise<SubmissionFullDetailResponse> =>
  apiFetch<SubmissionFullDetailResponse>(`/projects/${projectId}`, {
    method: "PATCH",
    persona,
    body: JSON.stringify(payload),
  });

export const deleteDraftProject = (
  persona: DemoPersonaKey,
  projectId: string
): Promise<void> =>
  apiFetch<void>(`/projects/${projectId}`, {
    method: "DELETE",
    persona,
  });

export const uploadProjectImage = (
  persona: DemoPersonaKey,
  projectId: string,
  formData: FormData
): Promise<ImageUploadResponse> =>
  apiFetch<ImageUploadResponse>(`/projects/${projectId}/images`, {
    method: "POST",
    persona,
    body: formData,
  });

export const deleteProjectImage = (
  persona: DemoPersonaKey,
  projectId: string,
  imageId: string
): Promise<ImageDeleteResponse> =>
  apiFetch<ImageDeleteResponse>(`/projects/${projectId}/images/${imageId}`, {
    method: "DELETE",
    persona,
  });

export const fetchSubmissionDetail = (
  persona: DemoPersonaKey,
  submissionId: string
): Promise<SubmissionFullDetailResponse> =>
  apiFetch<SubmissionFullDetailResponse>(`/submissions/${submissionId}`, { persona });

export const simulateSubmissionAI = (
  persona: DemoPersonaKey,
  submissionId: string,
  regenerateMode: "FULL" | "TITLES_ONLY" = "FULL"
): Promise<SimulateAIResponse> =>
  apiFetch<SimulateAIResponse>(`/submissions/${submissionId}/simulate-ai`, {
    method: "POST",
    persona,
    body: JSON.stringify({ regenerate_mode: regenerateMode }),
  });

export const updateSubmissionContent = (
  persona: DemoPersonaKey,
  submissionId: string,
  payload: ContentUpdateRequest
): Promise<SimulateAIResponse> =>
  apiFetch<SimulateAIResponse>(`/submissions/${submissionId}/content`, {
    method: "PATCH",
    persona,
    body: JSON.stringify(payload),
  });

export const scanSubmissionPrivacy = (
  persona: DemoPersonaKey,
  submissionId: string
): Promise<PrivacyScanResponse> =>
  apiFetch<PrivacyScanResponse>(`/submissions/${submissionId}/privacy/scan`, {
    method: "POST",
    persona,
  });

export const maskSubmissionPrivacy = (
  persona: DemoPersonaKey,
  submissionId: string,
  mode: "ALL" | "SELECTED",
  findingIds: string[] = []
): Promise<PrivacyMaskResponse> =>
  apiFetch<PrivacyMaskResponse>(`/submissions/${submissionId}/privacy/mask`, {
    method: "POST",
    persona,
    body: JSON.stringify({ mode, finding_ids: findingIds }),
  });

export const approveSubmissionContent = (
  persona: DemoPersonaKey,
  submissionId: string,
  payload: ConsentSubmitRequest
): Promise<ConsentSubmitResponse> =>
  apiFetch<ConsentSubmitResponse>(`/submissions/${submissionId}/approve-content`, {
    method: "POST",
    persona,
    body: JSON.stringify(payload),
  });

export const withdrawSubmission = (
  persona: DemoPersonaKey,
  submissionId: string,
  reason?: string
): Promise<WithdrawResponse> =>
  apiFetch<WithdrawResponse>(`/submissions/${submissionId}/withdraw`, {
    method: "POST",
    persona,
    body: JSON.stringify({ reason: reason ?? null }),
  });

// Admin Moderation APIs
export const fetchAdminStats = (persona: DemoPersonaKey): Promise<AdminStatsResponse> =>
  apiFetch<AdminStatsResponse>("/stats/admin", { persona });

export const fetchAdminQueue = (
  persona: DemoPersonaKey,
  params: {
    status?: string;
    course_code?: string;
    cohort_type?: string;
    privacy_risk_level?: string;
    sort?: string;
    limit?: number;
  } = {}
): Promise<ModerationQueueResponse> => {
  const sp = new URLSearchParams();
  if (params.status) sp.set("status", params.status);
  if (params.course_code) sp.set("course_code", params.course_code);
  if (params.cohort_type) sp.set("cohort_type", params.cohort_type);
  if (params.privacy_risk_level) sp.set("privacy_risk_level", params.privacy_risk_level);
  if (params.sort) sp.set("sort", params.sort);
  if (params.limit) sp.set("limit", String(params.limit));
  const qs = sp.toString();
  return apiFetch<ModerationQueueResponse>(`/admin/submissions${qs ? `?${qs}` : ""}`, {
    persona,
  });
};

export const fetchAdminSubmissionDetail = (
  persona: DemoPersonaKey,
  submissionId: string
): Promise<SubmissionFullDetailResponse> =>
  apiFetch<SubmissionFullDetailResponse>(`/admin/submissions/${submissionId}`, { persona });

export const adminApproveSubmission = (
  persona: DemoPersonaKey,
  submissionId: string,
  note?: string
): Promise<AdminApproveResponse> =>
  apiFetch<AdminApproveResponse>(`/admin/submissions/${submissionId}/approve`, {
    method: "POST",
    persona,
    body: JSON.stringify({ note: note ?? null }),
  });

export const adminRequestRevision = (
  persona: DemoPersonaKey,
  submissionId: string,
  reasonCategory: string,
  note: string
): Promise<AdminRevisionResponse> =>
  apiFetch<AdminRevisionResponse>(`/admin/submissions/${submissionId}/request-revision`, {
    method: "POST",
    persona,
    body: JSON.stringify({ reason_category: reasonCategory, note }),
  });

export const adminRejectSubmission = (
  persona: DemoPersonaKey,
  submissionId: string,
  reasonCategory: string,
  note: string
): Promise<AdminRejectResponse> =>
  apiFetch<AdminRejectResponse>(`/admin/submissions/${submissionId}/reject`, {
    method: "POST",
    persona,
    body: JSON.stringify({ reason_category: reasonCategory, note }),
  });

export const adminPublishSubmission = (
  persona: DemoPersonaKey,
  submissionId: string,
  payload: { is_highlighted: boolean; approve_and_publish: boolean; note?: string }
): Promise<AdminPublishResponse> =>
  apiFetch<AdminPublishResponse>(`/admin/submissions/${submissionId}/publish`, {
    method: "POST",
    persona,
    body: JSON.stringify(payload),
  });

export const adminToggleHighlight = (
  persona: DemoPersonaKey,
  submissionId: string,
  isHighlighted: boolean
): Promise<HighlightToggleResponse> =>
  apiFetch<HighlightToggleResponse>(`/admin/publications/${submissionId}/highlight`, {
    method: "PATCH",
    persona,
    body: JSON.stringify({ is_highlighted: isHighlighted }),
  });

export const adminUnpublishSubmission = (
  persona: DemoPersonaKey,
  submissionId: string,
  reasonCategory: string,
  note: string
): Promise<WithdrawResponse> =>
  apiFetch<WithdrawResponse>(`/admin/publications/${submissionId}/unpublish`, {
    method: "POST",
    persona,
    body: JSON.stringify({ reason_category: reasonCategory, note }),
  });

export const adminRestoreSubmission = (
  persona: DemoPersonaKey,
  submissionId: string,
  note?: string
): Promise<WithdrawResponse> =>
  apiFetch<WithdrawResponse>(`/admin/publications/${submissionId}/restore`, {
    method: "POST",
    persona,
    body: JSON.stringify({ note: note ?? null }),
  });

export const fetchAdminModerationHistory = (
  persona: DemoPersonaKey,
  limit = 100
): Promise<GlobalModerationHistoryResponse> =>
  apiFetch<GlobalModerationHistoryResponse>(`/admin/moderation-history?limit=${limit}`, {
    persona,
  });

// Public Showcase Gallery APIs
export const fetchGalleryCourses = (): Promise<PublicCourseDTO[]> =>
  apiFetch<PublicCourseDTO[]>("/gallery/courses");

export const fetchGalleryHighlights = (limit = 6): Promise<PublicProjectCardDTO[]> =>
  apiFetch<PublicProjectCardDTO[]>(`/gallery/highlights?limit=${limit}`);

export const fetchGalleryProjects = (
  params: {
    q?: string;
    course_code?: string;
    industry_domain?: string;
    tag?: string;
    highlighted_only?: boolean;
    sort?: string;
    page?: number;
    page_size?: number;
  } = {}
): Promise<PublicGallerySearchResponse> => {
  const sp = new URLSearchParams();
  if (params.q) sp.set("q", params.q);
  if (params.course_code) sp.set("course_code", params.course_code);
  if (params.industry_domain) sp.set("industry_domain", params.industry_domain);
  if (params.tag) sp.set("tag", params.tag);
  if (params.highlighted_only) sp.set("highlighted_only", "true");
  if (params.sort) sp.set("sort", params.sort);
  if (params.page) sp.set("page", String(params.page));
  if (params.page_size) sp.set("page_size", String(params.page_size));
  const qs = sp.toString();
  return apiFetch<PublicGallerySearchResponse>(`/gallery/projects${qs ? `?${qs}` : ""}`);
};

export const fetchGalleryProjectDetail = (
  publicSlug: string
): Promise<PublicProjectDetailDTO> =>
  apiFetch<PublicProjectDetailDTO>(`/gallery/projects/${encodeURIComponent(publicSlug)}`);
