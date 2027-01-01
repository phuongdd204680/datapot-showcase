"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import {
  AlertCircle,
  ArrowLeft,
  ImagePlus,
  Loader2,
  Shield,
  Sparkles,
  Trash2,
  Upload,
} from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { useToast } from "@/context/toast-context";
import {
  createProject,
  deleteProjectImage,
  getErrorMessage,
  resolveAssetUrl,
  updateProject,
  uploadProjectImage,
} from "@/lib/api";
import {
  COURSE_OPTIONS,
  INDUSTRY_DOMAINS,
  SAMPLE_SCREENSHOT_OPTIONS,
  TOOL_TAG_PRESETS,
} from "@/lib/constants";
import type {
  AttributionMode,
  CourseCode,
  DataOrigin,
  ScreenshotDTO,
  SubmissionFullDetailResponse,
} from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { SafeImage } from "@/components/shared/SafeImage";
import { ImageRedactionModal } from "@/components/student/ImageRedactionModal";

const BLOCKED_EXTENSIONS = [
  ".pbix",
  ".pbit",
  ".xlsx",
  ".xls",
  ".csv",
  ".tsv",
  ".parquet",
  ".sql",
  ".json",
  ".zip",
  ".rar",
  ".svg",
  ".html",
];

const intakeSchema = z.object({
  course_code: z.enum(["POWER_BI", "FABRIC", "AI_COPILOT", "DATA_ANALYTICS"]),
  industry_domain: z.string().min(2, "Please choose an industry domain."),
  tools_tags: z
    .array(z.string().min(2).max(40))
    .min(1, "Select at least 1 tool or technique tag.")
    .max(6, "Select at most 6 tool tags."),
  data_origin: z.enum(["SYNTHETIC_PUBLIC", "ANONYMIZED_WORKPLACE"]),
  attribution_mode: z.enum(["FULL_PROFILE", "ANONYMIZED_ORG"]),
  raw_problem_note: z
    .string()
    .min(20, "Please describe the business problem in at least 20 characters.")
    .max(4000),
  raw_approach_note: z
    .string()
    .min(20, "Please describe your technical approach in at least 20 characters.")
    .max(4000),
  raw_insights_note: z
    .string()
    .min(20, "Please describe key insights or outcomes in at least 20 characters.")
    .max(4000),
});

type IntakeFormValues = z.infer<typeof intakeSchema>;

interface ProjectIntakeFormProps {
  existingSubmission?: SubmissionFullDetailResponse | null;
}

export function ProjectIntakeForm({
  existingSubmission = null,
}: ProjectIntakeFormProps): React.JSX.Element {
  const router = useRouter();
  const { personaKey, activePersona } = usePersona();
  const { pushToast } = useToast();

  const isCorporate = activePersona.cohortType === "CORPORATE";
  const [projectId, setProjectId] = useState<string | null>(
    existingSubmission?.project_id ?? null
  );
  const [submissionId, setSubmissionId] = useState<string | null>(
    existingSubmission?.submission_id ?? null
  );
  const [screenshots, setScreenshots] = useState<ScreenshotDTO[]>(
    existingSubmission?.screenshots ?? []
  );
  const [customTagInput, setCustomTagInput] = useState("");
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [submittingAction, setSubmittingAction] = useState<"draft" | "ai" | null>(null);
  const [redactingImage, setRedactingImage] = useState<ScreenshotDTO | null>(null);

  const form = useForm<IntakeFormValues>({
    resolver: zodResolver(intakeSchema),
    defaultValues: {
      course_code: existingSubmission?.course_code ?? "POWER_BI",
      industry_domain: existingSubmission?.industry_domain ?? INDUSTRY_DOMAINS[0],
      tools_tags: existingSubmission?.tools_tags ?? ["Power BI", "DAX"],
      data_origin:
        existingSubmission?.data_origin ??
        (isCorporate ? "ANONYMIZED_WORKPLACE" : "SYNTHETIC_PUBLIC"),
      attribution_mode:
        existingSubmission?.attribution_mode ??
        (isCorporate ? "ANONYMIZED_ORG" : "FULL_PROFILE"),
      raw_problem_note: existingSubmission?.raw_problem_note ?? "",
      raw_approach_note: existingSubmission?.raw_approach_note ?? "",
      raw_insights_note: existingSubmission?.raw_insights_note ?? "",
    },
  });

  const { setValue } = form;

  useEffect(() => {
    if (!existingSubmission) {
      setProjectId(null);
      setSubmissionId(null);
      setScreenshots([]);
      setUploadError(null);
      setValue(
        "attribution_mode",
        isCorporate ? "ANONYMIZED_ORG" : "FULL_PROFILE"
      );
      setValue(
        "data_origin",
        isCorporate ? "ANONYMIZED_WORKPLACE" : "SYNTHETIC_PUBLIC"
      );
    }
  }, [personaKey, isCorporate, existingSubmission, setValue]);

  const selectedCourse = form.watch("course_code");
  const selectedTags = form.watch("tools_tags");
  const problemVal = form.watch("raw_problem_note");
  const approachVal = form.watch("raw_approach_note");
  const insightsVal = form.watch("raw_insights_note");

  const toggleTag = (tag: string) => {
    const current = form.getValues("tools_tags");
    if (current.includes(tag)) {
      form.setValue(
        "tools_tags",
        current.filter((item) => item !== tag),
        { shouldValidate: true }
      );
    } else if (current.length < 6) {
      form.setValue("tools_tags", [...current, tag], { shouldValidate: true });
    }
  };

  const addCustomTag = () => {
    const cleaned = customTagInput.trim();
    if (cleaned.length < 2 || cleaned.length > 40) return;
    const current = form.getValues("tools_tags");
    if (!current.includes(cleaned) && current.length < 6) {
      form.setValue("tools_tags", [...current, cleaned], { shouldValidate: true });
      setCustomTagInput("");
    }
  };

  const ensureProjectPersisted = async (
    values?: IntakeFormValues
  ): Promise<{ pid: string; sid: string }> => {
    const data = values ?? form.getValues();
    if (projectId && submissionId) {
      await updateProject(personaKey, projectId, {
        course_code: data.course_code,
        industry_domain: data.industry_domain,
        tools_tags: data.tools_tags,
        data_origin: data.data_origin,
        attribution_mode: data.attribution_mode,
        raw_problem_note: data.raw_problem_note,
        raw_approach_note: data.raw_approach_note,
        raw_insights_note: data.raw_insights_note,
      });
      return { pid: projectId, sid: submissionId };
    }

    const created = await createProject(personaKey, {
      course_code: data.course_code,
      industry_domain: data.industry_domain,
      tools_tags: data.tools_tags.length > 0 ? data.tools_tags : ["Power BI"],
      data_origin: data.data_origin,
      attribution_mode: data.attribution_mode,
      raw_problem_note: data.raw_problem_note,
      raw_approach_note: data.raw_approach_note,
      raw_insights_note: data.raw_insights_note,
    });
    setProjectId(created.project_id);
    setSubmissionId(created.submission_id);
    return { pid: created.project_id, sid: created.submission_id };
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    setUploadError(null);

    const lower = file.name.toLowerCase();
    const blocked = BLOCKED_EXTENSIONS.find((ext) => lower.endsWith(ext));
    if (blocked) {
      setUploadError(
        `File type '${blocked}' is blocked for data confidentiality. Please upload only static PNG, JPG, or WEBP screenshots (max 5 MB).`
      );
      return;
    }

    if (screenshots.length >= 3) {
      setUploadError("Maximum of 3 screenshots reached. Remove one before uploading another.");
      return;
    }

    setUploading(true);
    try {
      const { pid } = await ensureProjectPersisted();
      const fd = new FormData();
      fd.append("file", file);
      fd.append("is_redacted", "false");
      fd.append("caption", file.name.replace(/\.[^/.]+$/, ""));
      const res = await uploadProjectImage(personaKey, pid, fd);
      setScreenshots((prev) => [...prev, res.image]);
      pushToast({
        variant: "success",
        title: "Screenshot uploaded",
        description: `${res.image.caption} added (${res.total_screenshots}/3).`,
      });
    } catch (err) {
      setUploadError(getErrorMessage(err, "Upload failed."));
    } finally {
      setUploading(false);
    }
  };

  const handleAttachSample = async (sampleKey: string, label: string) => {
    setUploadError(null);
    if (screenshots.length >= 3) {
      setUploadError("Maximum of 3 screenshots reached.");
      return;
    }
    setUploading(true);
    try {
      const { pid } = await ensureProjectPersisted();
      const fd = new FormData();
      fd.append("sample_key", sampleKey);
      fd.append("is_redacted", sampleKey !== "sample_pbi_corp_unmasked" ? "true" : "false");
      fd.append("caption", label);
      const res = await uploadProjectImage(personaKey, pid, fd);
      setScreenshots((prev) => [...prev, res.image]);
      pushToast({
        variant: "success",
        title: "Demo screenshot attached",
        description: label,
      });
    } catch (err) {
      setUploadError(getErrorMessage(err, "Failed to attach sample screenshot."));
    } finally {
      setUploading(false);
    }
  };

  const handleRemoveImage = async (imageId: string) => {
    if (!projectId) return;
    setUploading(true);
    try {
      await deleteProjectImage(personaKey, projectId, imageId);
      setScreenshots((prev) => prev.filter((item) => item.id !== imageId));
      pushToast({ variant: "info", title: "Screenshot removed" });
    } catch (err) {
      setUploadError(getErrorMessage(err, "Could not remove screenshot."));
    } finally {
      setUploading(false);
    }
  };

  const handleSaveRedactedBlob = async (blob: Blob) => {
    if (!redactingImage) return;
    const { pid } = await ensureProjectPersisted();
    const fd = new FormData();
    fd.append("file", blob, "redacted_dashboard.png");
    fd.append("is_redacted", "true");
    fd.append("caption", `${redactingImage.caption} (Redacted)`);

    // Upload replacement BEFORE deleting old copy when below the 3-image cap (prevents data loss)
    if (screenshots.length < 3) {
      const uploaded = await uploadProjectImage(personaKey, pid, fd);
      await deleteProjectImage(personaKey, pid, redactingImage.id);
      setScreenshots((prev) => [
        ...prev.filter((item) => item.id !== redactingImage.id),
        uploaded.image,
      ]);
    } else {
      await deleteProjectImage(personaKey, pid, redactingImage.id);
      const uploaded = await uploadProjectImage(personaKey, pid, fd);
      setScreenshots((prev) => [
        ...prev.filter((item) => item.id !== redactingImage.id),
        uploaded.image,
      ]);
    }
    pushToast({
      variant: "success",
      title: "Flattened redacted PNG saved",
      description: "Masked regions are permanently baked into the uploaded bitmap.",
    });
  };

  const handleSaveDraft = async () => {
    setSubmittingAction("draft");
    try {
      await ensureProjectPersisted();
      pushToast({
        variant: "success",
        title: "Draft saved",
        description: "You can continue editing or run Simulated AI anytime.",
      });
      router.push("/student");
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Could not save draft",
        description: getErrorMessage(err),
      });
    } finally {
      setSubmittingAction(null);
    }
  };

  const onSubmitRunAI = form.handleSubmit(async (values) => {
    if (screenshots.length < 1) {
      setUploadError("Attach at least 1 static screenshot or demo sample before running Simulated AI.");
      return;
    }
    setSubmittingAction("ai");
    try {
      const { sid } = await ensureProjectPersisted(values);
      router.push(`/student/submissions/${sid}/processing`);
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Unable to start AI simulation",
        description: getErrorMessage(err),
      });
      setSubmittingAction(null);
    }
  });

  const loadCorporateDemoNotes = () => {
    form.setValue("course_code", "POWER_BI");
    form.setValue("industry_domain", "Retail & E-Commerce");
    form.setValue("tools_tags", ["Power BI", "DAX", "Star Schema", "Power Query"]);
    form.setValue(
      "raw_problem_note",
      "Theo dõi doanh thu 12 cửa hàng của Công ty TNHH Sao Việt, trước đây ghép file Excel thủ công mất 2 ngày mỗi tuần và dễ sai lệch tồn kho."
    );
    form.setValue(
      "raw_approach_note",
      "Làm sạch dữ liệu tự động bằng Power Query, thiết kế mô hình Star Schema gồm 5 bảng chiều và viết nhóm hàm DAX Time Intelligence."
    );
    form.setValue(
      "raw_insights_note",
      "Phát hiện nhóm hàng FMCG tồn kho cao tại khu vực miền Trung, tổng doanh thu quý đạt 48.5 tỷ VNĐ. Liên hệ nam.tran@saoviet.vn hoặc 0912345678."
    );
    pushToast({
      variant: "info",
      title: "Synthetic demo notes filled",
      description: "Contains synthetic PII/company data to demonstrate Privacy Scanner & Masking.",
    });
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link
          href="/student"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          <span>Back to Student Dashboard</span>
        </Link>
        <Button type="button" variant="secondary" size="sm" onClick={loadCorporateDemoNotes}>
          <Sparkles className="h-3.5 w-3.5 text-violet-600" aria-hidden="true" />
          <span>Fill Synthetic Demo Notes</span>
        </Button>
      </div>

      <form onSubmit={onSubmitRunAI} className="space-y-6">
        {/* Section 1: Course & Context */}
        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <CardTitle>1. Course Track & Project Context</CardTitle>
                <CardDescription>
                  Select the Datapot course track, industry domain, and tools applied.
                </CardDescription>
              </div>
              <Badge variant={isCorporate ? "blue" : "neutral"}>
                {isCorporate ? "Corporate Cohort (B2B)" : "Open Cohort"}
              </Badge>
            </div>
          </CardHeader>
          <CardContent className="space-y-5">
            <div className="grid gap-3 sm:grid-cols-2">
              {COURSE_OPTIONS.map((course) => {
                const active = selectedCourse === course.code;
                return (
                  <button
                    key={course.code}
                    type="button"
                    onClick={() =>
                      form.setValue("course_code", course.code as CourseCode, {
                        shouldValidate: true,
                      })
                    }
                    className={`rounded-xl border p-4 text-left transition-colors ${
                      active
                        ? "border-blue-600 bg-blue-50/70 ring-1 ring-blue-600"
                        : "border-slate-200 bg-white hover:border-slate-300"
                    }`}
                  >
                    <p className="text-sm font-semibold text-slate-900">{course.shortName}</p>
                    <p className="mt-1 text-xs text-slate-600">{course.description}</p>
                  </button>
                );
              })}
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="industry_domain">Industry Domain</Label>
                <Select
                  value={form.watch("industry_domain")}
                  onValueChange={(val) =>
                    form.setValue("industry_domain", val, { shouldValidate: true })
                  }
                >
                  <SelectTrigger id="industry_domain">
                    <SelectValue placeholder="Choose domain" />
                  </SelectTrigger>
                  <SelectContent>
                    {INDUSTRY_DOMAINS.map((domain) => (
                      <SelectItem key={domain} value={domain}>
                        {domain}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="custom_tag">Add Custom Skill Tag (max 6 total)</Label>
                <div className="flex gap-2">
                  <Input
                    id="custom_tag"
                    value={customTagInput}
                    onChange={(e) => setCustomTagInput(e.target.value)}
                    placeholder="e.g. Lakehouse, RAG..."
                    onKeyDown={(e) => {
                      if (e.key === "Enter") {
                        e.preventDefault();
                        addCustomTag();
                      }
                    }}
                  />
                  <Button type="button" variant="secondary" onClick={addCustomTag}>
                    Add
                  </Button>
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <Label>Tools & Techniques ({selectedTags.length} / 6 selected)</Label>
              <div className="flex flex-wrap gap-2">
                {Array.from(new Set([...TOOL_TAG_PRESETS, ...selectedTags])).map((tag) => {
                  const chosen = selectedTags.includes(tag);
                  return (
                    <button
                      key={tag}
                      type="button"
                      onClick={() => toggleTag(tag)}
                      className={`rounded-md border px-2.5 py-1 text-xs font-medium transition-colors ${
                        chosen
                          ? "border-blue-600 bg-blue-600 text-white"
                          : "border-slate-200 bg-slate-50 text-slate-700 hover:border-slate-300"
                      }`}
                    >
                      {tag}
                    </button>
                  );
                })}
              </div>
              {form.formState.errors.tools_tags ? (
                <p className="text-xs text-red-600">
                  {form.formState.errors.tools_tags.message}
                </p>
              ) : null}
            </div>
          </CardContent>
        </Card>

        {/* Section 2: Guided Raw Notes */}
        <Card>
          <CardHeader>
            <CardTitle>2. Guided Project Notes (3 Short Prompts)</CardTitle>
            <CardDescription>
              Write natural bullet notes in Vietnamese or English. The offline Simulated AI
              Engine will synthesize a structured case study without inventing unstated metrics.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <Label htmlFor="raw_problem_note">
                  Business Problem / Goal (Bài toán hoặc mục tiêu dự án)
                </Label>
                <span className="font-mono text-xs text-slate-500">
                  {problemVal.length} / 4000
                </span>
              </div>
              <Textarea
                id="raw_problem_note"
                rows={3}
                placeholder="Mô tả khó khăn hiện tại, đối tượng sử dụng báo cáo/ứng dụng và mục tiêu dự án..."
                {...form.register("raw_problem_note")}
              />
              {form.formState.errors.raw_problem_note ? (
                <p className="text-xs text-red-600">
                  {form.formState.errors.raw_problem_note.message}
                </p>
              ) : null}
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <Label htmlFor="raw_approach_note">
                  Technical Approach & Solution (Cách thực hiện & công cụ áp dụng)
                </Label>
                <span className="font-mono text-xs text-slate-500">
                  {approachVal.length} / 4000
                </span>
              </div>
              <Textarea
                id="raw_approach_note"
                rows={3}
                placeholder="Nêu rõ kiến trúc dữ liệu, mô hình Star Schema / Medallion / DAX / Prompt kỹ thuật đã áp dụng..."
                {...form.register("raw_approach_note")}
              />
              {form.formState.errors.raw_approach_note ? (
                <p className="text-xs text-red-600">
                  {form.formState.errors.raw_approach_note.message}
                </p>
              ) : null}
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <Label htmlFor="raw_insights_note">
                  Key Insights & Learning Outcome (Phát hiện chính & giá trị mang lại)
                </Label>
                <span className="font-mono text-xs text-slate-500">
                  {insightsVal.length} / 4000
                </span>
              </div>
              <Textarea
                id="raw_insights_note"
                rows={3}
                placeholder="Chia sẻ phát hiện phân tích, quyết định nghiệp vụ được hỗ trợ hoặc bài học tâm đắc..."
                {...form.register("raw_insights_note")}
              />
              {form.formState.errors.raw_insights_note ? (
                <p className="text-xs text-red-600">
                  {form.formState.errors.raw_insights_note.message}
                </p>
              ) : null}
            </div>
          </CardContent>
        </Card>

        {/* Section 3: Static Screenshots & Visual Redaction */}
        <Card>
          <CardHeader>
            <CardTitle>3. Static Screenshots & Visual Redaction ({screenshots.length}/3)</CardTitle>
            <CardDescription>
              Only static raster images (PNG, JPG, WEBP ≤ 5 MB) are accepted. Raw BI or dataset
              files (.pbix, .xlsx, .csv, .parquet, .svg) are strictly blocked.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {uploadError ? (
              <div
                role="alert"
                className="flex items-start gap-2.5 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-800"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-red-600" aria-hidden="true" />
                <span>{uploadError}</span>
              </div>
            ) : null}

            <label
              htmlFor="screenshot-file-input"
              className="flex cursor-pointer flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed border-slate-300 bg-slate-50/60 p-6 text-center transition-colors hover:border-blue-500 hover:bg-blue-50/40"
            >
              {uploading ? (
                <Loader2 className="h-6 w-6 animate-spin text-blue-600" aria-hidden="true" />
              ) : (
                <Upload className="h-6 w-6 text-slate-500" aria-hidden="true" />
              )}
              <span className="text-sm font-medium text-slate-800">
                Click to upload a static PNG, JPG, or WEBP screenshot
              </span>
              <span className="text-xs text-slate-500">
                PNG, JPG, WEBP ≤ 5 MB · Raw .pbix, .xlsx, .csv blocked automatically
              </span>
              <input
                id="screenshot-file-input"
                type="file"
                accept=".png,.jpg,.jpeg,.webp,image/png,image/jpeg,image/webp"
                className="sr-only"
                disabled={uploading || screenshots.length >= 3}
                onChange={(e) => void handleFileUpload(e)}
              />
            </label>

            <div className="space-y-2">
              <p className="text-xs font-medium text-slate-700">
                Or pick a pre-generated synthetic demo screenshot (1 click):
              </p>
              <div className="grid gap-2 sm:grid-cols-2">
                {SAMPLE_SCREENSHOT_OPTIONS.map((sample) => (
                  <button
                    key={sample.key}
                    type="button"
                    disabled={uploading || screenshots.length >= 3}
                    onClick={() => void handleAttachSample(sample.key, sample.label)}
                    className="flex items-start gap-2.5 rounded-lg border border-slate-200 bg-white p-3 text-left transition-colors hover:border-blue-400 hover:bg-blue-50/40 disabled:opacity-50"
                  >
                    <ImagePlus
                      className="mt-0.5 h-4 w-4 shrink-0 text-blue-600"
                      aria-hidden="true"
                    />
                    <div className="min-w-0">
                      <p className="text-xs font-semibold text-slate-800">{sample.label}</p>
                      <p className="text-[11px] text-slate-500">{sample.description}</p>
                    </div>
                  </button>
                ))}
              </div>
            </div>

            {screenshots.length > 0 ? (
              <div className="grid gap-3 sm:grid-cols-3">
                {screenshots.map((shot) => (
                  <div
                    key={shot.id}
                    className="overflow-hidden rounded-lg border border-slate-200 bg-white"
                  >
                    <div className="relative aspect-[16/10] bg-slate-100">
                      <SafeImage
                        src={resolveAssetUrl(shot.url, personaKey)}
                        alt={shot.caption}
                        className="h-full w-full object-cover"
                        fallbackLabel="Preview unavailable"
                      />
                      {shot.is_redacted ? (
                        <Badge
                          variant="emeraldSolid"
                          className="absolute left-2 top-2 text-[10px]"
                        >
                          Redacted
                        </Badge>
                      ) : null}
                    </div>
                    <div className="space-y-2 p-2.5">
                      <p className="truncate text-xs font-medium text-slate-800">
                        {shot.caption}
                      </p>
                      <div className="flex items-center gap-1.5">
                        <Button
                          type="button"
                          variant="secondary"
                          size="sm"
                          className="h-7 flex-1 text-[11px]"
                          onClick={() => setRedactingImage(shot)}
                        >
                          Mask / Blur
                        </Button>
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          aria-label="Remove screenshot"
                          className="h-7 px-2 text-red-600 hover:bg-red-50 hover:text-red-700"
                          onClick={() => void handleRemoveImage(shot.id)}
                        >
                          <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                        </Button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : null}
          </CardContent>
        </Card>

        {/* Section 4: Data Origin & Attribution */}
        <Card>
          <CardHeader>
            <CardTitle>4. Data Sensitivity & Public Attribution</CardTitle>
            <CardDescription>
              Control how your dataset origin and employer profile appear if published.
            </CardDescription>
          </CardHeader>
          <CardContent className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-1.5">
              <Label htmlFor="data_origin">Data Origin Declaration</Label>
              <Select
                value={form.watch("data_origin")}
                onValueChange={(val) =>
                  form.setValue("data_origin", val as DataOrigin, { shouldValidate: true })
                }
              >
                <SelectTrigger id="data_origin">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="SYNTHETIC_PUBLIC">
                    100% Synthetic / Public Dataset
                  </SelectItem>
                  <SelectItem value="ANONYMIZED_WORKPLACE">
                    Anonymized Workplace Scenario
                  </SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="attribution_mode">Public Attribution Mode</Label>
              <Select
                value={form.watch("attribution_mode")}
                onValueChange={(val) =>
                  form.setValue("attribution_mode", val as AttributionMode, {
                    shouldValidate: true,
                  })
                }
              >
                <SelectTrigger id="attribution_mode">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="FULL_PROFILE">
                    Full Profile (Show Name, Role & Cohort)
                  </SelectItem>
                  <SelectItem value="ANONYMIZED_ORG">
                    Anonymized Org (Hide Employer & Corporate Batch)
                  </SelectItem>
                </SelectContent>
              </Select>
            </div>

            {isCorporate ? (
              <div className="flex items-start gap-2.5 rounded-lg border border-blue-200 bg-blue-50 p-3 text-xs text-blue-800 sm:col-span-2">
                <Shield className="mt-0.5 h-4 w-4 shrink-0 text-blue-600" aria-hidden="true" />
                <span>
                  Corporate cohort guardrail active: employer name and corporate batch code are
                  automatically suppressed publicly when <strong>ANONYMIZED_ORG</strong> is
                  selected, and all company names or exact financials are flagged as CRITICAL.
                </span>
              </div>
            ) : null}
          </CardContent>
        </Card>

        {/* Sticky Bottom Action Bar */}
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
          <Button type="button" variant="ghost" asChild>
            <Link href="/student">Cancel</Link>
          </Button>
          <div className="flex flex-wrap items-center gap-2">
            <Button
              type="button"
              variant="secondary"
              disabled={submittingAction !== null}
              onClick={() => void handleSaveDraft()}
            >
              {submittingAction === "draft" ? (
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              ) : null}
              <span>Save as Draft</span>
            </Button>
            <Button
              type="submit"
              variant="ai"
              disabled={submittingAction !== null}
            >
              {submittingAction === "ai" ? (
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              ) : (
                <Sparkles className="h-4 w-4" aria-hidden="true" />
              )}
              <span>Generate Showcase Draft with Simulated AI</span>
            </Button>
          </div>
        </div>
      </form>

      <ImageRedactionModal
        open={redactingImage !== null}
        imageUrl={redactingImage?.url ?? null}
        caption={redactingImage?.caption}
        onClose={() => setRedactingImage(null)}
        onSaveFlattened={handleSaveRedactedBlob}
      />
    </div>
  );
}
