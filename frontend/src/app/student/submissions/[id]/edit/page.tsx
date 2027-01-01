"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import {
  AlertTriangle,
  ArrowLeft,
  ChevronDown,
  ChevronUp,
  Loader2,
  Save,
  Send,
  ShieldCheck,
} from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { useToast } from "@/context/toast-context";
import {
  approveSubmissionContent,
  deleteProjectImage,
  fetchSubmissionDetail,
  getErrorMessage,
  maskSubmissionPrivacy,
  resolveAssetUrl,
  scanSubmissionPrivacy,
  updateProject,
  updateSubmissionContent,
  uploadProjectImage,
} from "@/lib/api";
import type {
  AttributionMode,
  ScreenshotDTO,
  SubmissionFullDetailResponse,
} from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Checkbox } from "@/components/ui/checkbox";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { PageHeader } from "@/components/shared/PageHeader";
import { RoleGuardCard } from "@/components/shared/RoleGuardCard";
import { SafeImage } from "@/components/shared/SafeImage";
import { StatusBadge } from "@/components/shared/StatusBadge";
import { ImageRedactionModal } from "@/components/student/ImageRedactionModal";
import { PrivacySidebar } from "@/components/student/PrivacySidebar";
import { QualityScoreCard } from "@/components/student/QualityScoreCard";

const editorSchema = z.object({
  selected_title: z.string().min(10, "Title must be at least 10 characters.").max(255),
  executive_summary: z.string().min(20, "Executive summary must be at least 20 characters.").max(4000),
  challenge_section: z.string().min(20, "Challenge section must be at least 20 characters.").max(4000),
  solution_section: z.string().min(20, "Solution section must be at least 20 characters.").max(4000),
  insights_section: z.string().min(20, "Insights section must be at least 20 characters.").max(4000),
  social_caption: z.string().min(20, "Social caption must be at least 20 characters.").max(4000),
});

type EditorFormValues = z.infer<typeof editorSchema>;

export default function StudentSubmissionEditPage(): React.JSX.Element {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const { personaKey, activePersona } = usePersona();
  const { pushToast } = useToast();

  const [data, setData] = useState<SubmissionFullDetailResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showRawNotes, setShowRawNotes] = useState(false);

  const [saving, setSaving] = useState(false);
  const [masking, setMasking] = useState(false);
  const [scanning, setScanning] = useState(false);
  const [submittingConsent, setSubmittingConsent] = useState(false);
  const [redactingImage, setRedactingImage] = useState<ScreenshotDTO | null>(null);

  // Student Consent Gate states
  const [attributionMode, setAttributionMode] = useState<AttributionMode>("FULL_PROFILE");
  const [chkIp, setChkIp] = useState(false);
  const [chkSanitized, setChkSanitized] = useState(false);
  const [chkPublish, setChkPublish] = useState(false);

  const form = useForm<EditorFormValues>({
    resolver: zodResolver(editorSchema),
    defaultValues: {
      selected_title: "",
      executive_summary: "",
      challenge_section: "",
      solution_section: "",
      insights_section: "",
      social_caption: "",
    },
  });

  const { reset } = form;

  const syncFormFromData = useCallback(
    (detail: SubmissionFullDetailResponse) => {
      setAttributionMode(detail.attribution_mode);
      if (detail.generated_content) {
        reset({
          selected_title: detail.generated_content.selected_title,
          executive_summary: detail.generated_content.executive_summary,
          challenge_section: detail.generated_content.challenge_section,
          solution_section: detail.generated_content.solution_section,
          insights_section: detail.generated_content.insights_section,
          social_caption: detail.generated_content.social_caption,
        });
      }
    },
    [reset]
  );

  const load = useCallback(async () => {
    if (activePersona.role !== "STUDENT" || !params.id) return;
    setLoading(true);
    setError(null);
    try {
      const detail = await fetchSubmissionDetail(personaKey, params.id);
      if (!["AI_GENERATED", "REVISION_REQUESTED"].includes(detail.status)) {
        router.replace(`/student/submissions/${detail.submission_id}`);
        return;
      }
      setData(detail);
      syncFormFromData(detail);
    } catch (err) {
      setError(getErrorMessage(err, "Unable to load content editor."));
    } finally {
      setLoading(false);
    }
  }, [activePersona.role, params.id, personaKey, router, syncFormFromData]);

  useEffect(() => {
    void load();
  }, [load]);

  if (activePersona.role !== "STUDENT") {
    return (
      <RoleGuardCard
        requiredRole="STUDENT"
        recommendedPersonaKey="student-open-01"
        recommendedPersonaLabel="Student Demo Persona"
        workspaceName="Student Portal"
      />
    );
  }

  const persistCurrentEdits = async (): Promise<SubmissionFullDetailResponse | null> => {
    if (!params.id) return null;
    const valid = await form.trigger();
    if (!valid) return null;

    setSaving(true);
    try {
      await updateSubmissionContent(personaKey, params.id, form.getValues());
      const fresh = await fetchSubmissionDetail(personaKey, params.id);
      setData(fresh);
      syncFormFromData(fresh);
      return fresh;
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Failed to save edits",
        description: getErrorMessage(err),
      });
      return null;
    } finally {
      setSaving(false);
    }
  };

  const handleSaveEdits = async () => {
    const fresh = await persistCurrentEdits();
    if (fresh) {
      pushToast({
        variant: "success",
        title: "Edits saved & re-scored",
        description: `Quality Score: ${fresh.quality_evaluation?.quality_score ?? 0}/100`,
      });
    }
  };

  const handleMaskAll = async () => {
    if (!params.id) return;
    setMasking(true);
    try {
      if (form.formState.isDirty) {
        await updateSubmissionContent(personaKey, params.id, form.getValues());
      }
      const res = await maskSubmissionPrivacy(personaKey, params.id, "ALL");
      const fresh = await fetchSubmissionDetail(personaKey, params.id);
      setData(fresh);
      syncFormFromData(fresh);
      pushToast({
        variant: "success",
        title: `Masked ${res.masked_count} sensitive finding(s)`,
        description: "Original raw notes remain preserved separately.",
      });
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Masking failed",
        description: getErrorMessage(err),
      });
    } finally {
      setMasking(false);
    }
  };

  const handleMaskSingle = async (findingId: string) => {
    if (!params.id) return;
    setMasking(true);
    try {
      if (form.formState.isDirty) {
        await updateSubmissionContent(personaKey, params.id, form.getValues());
      }
      await maskSubmissionPrivacy(personaKey, params.id, "SELECTED", [findingId]);
      const fresh = await fetchSubmissionDetail(personaKey, params.id);
      setData(fresh);
      syncFormFromData(fresh);
      pushToast({ variant: "success", title: "Sensitive span masked" });
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Masking failed",
        description: getErrorMessage(err),
      });
    } finally {
      setMasking(false);
    }
  };

  const handleRescan = async () => {
    if (!params.id) return;
    setScanning(true);
    try {
      if (form.formState.isDirty) {
        await updateSubmissionContent(personaKey, params.id, form.getValues());
      }
      await scanSubmissionPrivacy(personaKey, params.id);
      const fresh = await fetchSubmissionDetail(personaKey, params.id);
      setData(fresh);
      syncFormFromData(fresh);
      pushToast({ variant: "info", title: "Privacy & quality score refreshed" });
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Re-scan failed",
        description: getErrorMessage(err),
      });
    } finally {
      setScanning(false);
    }
  };

  const handleSaveRedactedBlob = async (blob: Blob) => {
    if (!data || !redactingImage) return;
    const fd = new FormData();
    fd.append("file", blob, "redacted_dashboard.png");
    fd.append("is_redacted", "true");
    fd.append("caption", `${redactingImage.caption} (Redacted)`);
    if (data.screenshots.length < 3) {
      await uploadProjectImage(personaKey, data.project_id, fd);
      await deleteProjectImage(personaKey, data.project_id, redactingImage.id);
    } else {
      await deleteProjectImage(personaKey, data.project_id, redactingImage.id);
      await uploadProjectImage(personaKey, data.project_id, fd);
    }
    const fresh = await fetchSubmissionDetail(personaKey, data.submission_id);
    setData(fresh);
    pushToast({
      variant: "success",
      title: "Redacted screenshot updated",
    });
  };

  const handleConsentSubmit = async () => {
    if (!params.id) return;
    setSubmittingConsent(true);
    try {
      let current = data;
      if (form.formState.isDirty || !current?.generated_content) {
        current = await persistCurrentEdits();
      }
      if (!current?.generated_content) return;

      if (attributionMode !== current.attribution_mode) {
        current = await updateProject(personaKey, current.project_id, {
          attribution_mode: attributionMode,
        });
        setData(current);
      }
      if (!current?.generated_content) return;

      const res = await approveSubmissionContent(personaKey, params.id, {
        confirmed_ip_ownership: chkIp,
        confirmed_data_sanitized: chkSanitized,
        confirmed_publish_approval: chkPublish,
        approved_attribution_mode: attributionMode,
        approved_content_hash: current.generated_content.content_hash,
      });
      pushToast({
        variant: "success",
        title: `Consent v${res.consent_receipt.consent_version} recorded`,
        description: "Submission sent to Admin Moderation Queue.",
      });
      router.push(`/student/submissions/${params.id}`);
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Cannot submit for moderation",
        description: getErrorMessage(err),
      });
      // Refresh detail so student sees updated hash or any newly detected critical alerts
      const fresh = await fetchSubmissionDetail(personaKey, params.id).catch(() => null);
      if (fresh) {
        setData(fresh);
      }
    } finally {
      setSubmittingConsent(false);
    }
  };

  const openCriticalCount = data?.privacy_report?.open_critical_count ?? 0;
  const screenshotCount = data?.screenshots.length ?? 0;
  const canSignConsent =
    openCriticalCount === 0 &&
    screenshotCount >= 1 &&
    chkIp &&
    chkSanitized &&
    chkPublish &&
    !submittingConsent &&
    !saving;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Link
          href="/student"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          <span>Back to Student Dashboard</span>
        </Link>
        {data ? (
          <Button variant="ghost" size="sm" asChild>
            <Link href={`/student/submissions/${data.submission_id}/results`}>
              View AI Diagnostic Summary
            </Link>
          </Button>
        ) : null}
      </div>

      <PageHeader
        title="Content Editor & Student Consent Gate"
        description="Edit any section freely, mask sensitive data, and explicitly confirm your publishing consent before moderation."
        badge={data ? <StatusBadge status={data.status} /> : null}
        actions={
          <Button
            type="button"
            variant="secondary"
            disabled={saving || loading}
            onClick={() => void handleSaveEdits()}
          >
            {saving ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            ) : (
              <Save className="h-4 w-4" aria-hidden="true" />
            )}
            <span>Save Edits & Re-Score</span>
          </Button>
        }
      />

      {loading ? (
        <div className="grid gap-6 lg:grid-cols-12">
          <Skeleton className="h-[520px] lg:col-span-8" />
          <Skeleton className="h-[520px] lg:col-span-4" />
        </div>
      ) : error || !data || !data.generated_content ? (
        <ErrorBanner message={error ?? "Unable to load editor."} onRetry={() => void load()} />
      ) : (
        <>
          {/* Pinned Moderator Feedback Banner for REVISION_REQUESTED */}
          {data.status === "REVISION_REQUESTED" && data.latest_feedback ? (
            <div className="flex items-start gap-3 rounded-xl border border-amber-300 bg-amber-50 p-4 text-amber-900">
              <AlertTriangle
                className="mt-0.5 h-5 w-5 shrink-0 text-amber-600"
                aria-hidden="true"
              />
              <div className="space-y-1">
                <p className="text-sm font-semibold">
                  Moderator Revision Request (Revision #{data.revision_number})
                </p>
                <p className="text-sm text-amber-800">{data.latest_feedback}</p>
                <p className="text-xs text-amber-700">
                  Update your text or screenshot below, then re-confirm consent to submit
                  Consent v{(data.consent_history.length || 0) + 1}.
                </p>
              </div>
            </div>
          ) : null}

          <div className="grid gap-6 lg:grid-cols-12">
            {/* Main Editor Column (8 cols) */}
            <div className="space-y-6 lg:col-span-8">
              {/* Collapsible Raw Student Notes (Original Content Preserved Separately) */}
              <Card>
                <button
                  type="button"
                  onClick={() => setShowRawNotes((prev) => !prev)}
                  className="flex w-full items-center justify-between p-4 text-left"
                >
                  <div>
                    <p className="text-sm font-semibold text-slate-900">
                      Original Raw Student Notes (Preserved Separately)
                    </p>
                    <p className="text-xs text-slate-500">
                      Masking edits only the showcase draft below — your raw notes remain intact.
                    </p>
                  </div>
                  {showRawNotes ? (
                    <ChevronUp className="h-4 w-4 text-slate-500" aria-hidden="true" />
                  ) : (
                    <ChevronDown className="h-4 w-4 text-slate-500" aria-hidden="true" />
                  )}
                </button>
                {showRawNotes ? (
                  <CardContent className="space-y-3 border-t border-slate-200 pt-4 text-xs text-slate-700">
                    <div>
                      <p className="font-semibold text-slate-900">Problem Note:</p>
                      <p className="mt-0.5 rounded bg-slate-100 p-2.5">
                        {data.raw_problem_note}
                      </p>
                    </div>
                    <div>
                      <p className="font-semibold text-slate-900">Approach Note:</p>
                      <p className="mt-0.5 rounded bg-slate-100 p-2.5">
                        {data.raw_approach_note}
                      </p>
                    </div>
                    <div>
                      <p className="font-semibold text-slate-900">Insights Note:</p>
                      <p className="mt-0.5 rounded bg-slate-100 p-2.5">
                        {data.raw_insights_note}
                      </p>
                    </div>
                  </CardContent>
                ) : null}
              </Card>

              {/* Editable Showcase Content */}
              <Card>
                <CardHeader>
                  <CardTitle>Showcase Case Study Draft</CardTitle>
                  <CardDescription>
                    Pick one of the AI title suggestions or write your own, and polish each section.
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label>Quick-Pick Title Candidates</Label>
                    <div className="flex flex-col gap-1.5">
                      {data.generated_content.title_candidates.map((candidate, idx) => (
                        <button
                          key={idx}
                          type="button"
                          onClick={() =>
                            form.setValue("selected_title", candidate, { shouldDirty: true })
                          }
                          className={`rounded-lg border px-3 py-2 text-left text-xs transition-colors ${
                            form.watch("selected_title") === candidate
                              ? "border-blue-600 bg-blue-50 font-medium text-blue-900"
                              : "border-slate-200 bg-white text-slate-700 hover:border-slate-300"
                          }`}
                        >
                          {candidate}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="space-y-1.5">
                    <Label htmlFor="selected_title">Selected Project Title</Label>
                    <Input id="selected_title" {...form.register("selected_title")} />
                    {form.formState.errors.selected_title ? (
                      <p className="text-xs text-red-600">
                        {form.formState.errors.selected_title.message}
                      </p>
                    ) : null}
                  </div>

                  <div className="space-y-1.5">
                    <Label htmlFor="executive_summary">1. Executive Summary</Label>
                    <Textarea
                      id="executive_summary"
                      rows={3}
                      {...form.register("executive_summary")}
                    />
                    {form.formState.errors.executive_summary ? (
                      <p className="text-xs text-red-600">
                        {form.formState.errors.executive_summary.message}
                      </p>
                    ) : null}
                  </div>

                  <div className="space-y-1.5">
                    <Label htmlFor="challenge_section">2. Business Challenge</Label>
                    <Textarea
                      id="challenge_section"
                      rows={4}
                      {...form.register("challenge_section")}
                    />
                    {form.formState.errors.challenge_section ? (
                      <p className="text-xs text-red-600">
                        {form.formState.errors.challenge_section.message}
                      </p>
                    ) : null}
                  </div>

                  <div className="space-y-1.5">
                    <Label htmlFor="solution_section">3. Technical Solution & Architecture</Label>
                    <Textarea
                      id="solution_section"
                      rows={4}
                      {...form.register("solution_section")}
                    />
                    {form.formState.errors.solution_section ? (
                      <p className="text-xs text-red-600">
                        {form.formState.errors.solution_section.message}
                      </p>
                    ) : null}
                  </div>

                  <div className="space-y-1.5">
                    <Label htmlFor="insights_section">4. Key Insights & Business Value</Label>
                    <Textarea
                      id="insights_section"
                      rows={4}
                      {...form.register("insights_section")}
                    />
                    {form.formState.errors.insights_section ? (
                      <p className="text-xs text-red-600">
                        {form.formState.errors.insights_section.message}
                      </p>
                    ) : null}
                  </div>

                  <div className="space-y-1.5">
                    <Label htmlFor="social_caption">Ready-to-Share Social Caption</Label>
                    <Textarea
                      id="social_caption"
                      rows={3}
                      {...form.register("social_caption")}
                    />
                    {form.formState.errors.social_caption ? (
                      <p className="text-xs text-red-600">
                        {form.formState.errors.social_caption.message}
                      </p>
                    ) : null}
                  </div>
                </CardContent>
              </Card>

              {/* Screenshots Strip with Canvas Redaction */}
              <Card>
                <CardHeader>
                  <CardTitle>Attached Static Screenshots ({data.screenshots.length}/3)</CardTitle>
                  <CardDescription>
                    Inspect visuals carefully and use Mask / Blur if any logo or metric needs hiding.
                  </CardDescription>
                </CardHeader>
                <CardContent className="grid gap-3 sm:grid-cols-3">
                  {data.screenshots.map((shot) => (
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
                      <div className="p-2.5">
                        <p className="truncate text-xs font-medium text-slate-800">
                          {shot.caption}
                        </p>
                        <Button
                          type="button"
                          variant="secondary"
                          size="sm"
                          className="mt-2 h-7 w-full text-[11px]"
                          onClick={() => setRedactingImage(shot)}
                        >
                          Mask / Blur Regions
                        </Button>
                      </div>
                    </div>
                  ))}
                </CardContent>
              </Card>

              {/* Mandatory 3-Checkbox Student Publishing Consent Gate */}
              <Card className="border-emerald-200 bg-emerald-50/40">
                <CardHeader>
                  <div className="flex items-center gap-2">
                    <ShieldCheck className="h-5 w-5 text-emerald-700" aria-hidden="true" />
                    <CardTitle>Student Publishing Consent Gate</CardTitle>
                  </div>
                  <CardDescription>
                    Your explicit approval is cryptographically bound to the exact saved draft
                    hash (<code className="font-mono text-[11px]">{data.generated_content.content_hash.slice(0, 12)}...</code>).
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {openCriticalCount > 0 ? (
                    <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-800">
                      <strong>Submission Blocked:</strong> {openCriticalCount} open CRITICAL
                      privacy finding(s) remain. Use{" "}
                      <strong>Mask All Sensitive Data</strong> in the sidebar to unlock consent.
                    </div>
                  ) : null}

                  <div className="space-y-1.5">
                    <Label htmlFor="consent_attribution">Public Attribution Mode</Label>
                    <Select
                      value={attributionMode}
                      onValueChange={(val) => setAttributionMode(val as AttributionMode)}
                    >
                      <SelectTrigger id="consent_attribution" className="bg-white">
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

                  <div className="space-y-3 rounded-lg border border-emerald-200 bg-white p-4">
                    <label className="flex cursor-pointer items-start gap-3 text-sm text-slate-700">
                      <Checkbox
                        checked={chkIp}
                        onCheckedChange={(checked) => setChkIp(checked === true)}
                        className="mt-0.5"
                      />
                      <span>
                        <strong>1. Originality & IP Ownership:</strong> I confirm this is my
                        learning project. I retain IP ownership and grant Datapot a revocable
                        display license for Góc sản phẩm học viên.
                      </span>
                    </label>

                    <label className="flex cursor-pointer items-start gap-3 text-sm text-slate-700">
                      <Checkbox
                        checked={chkSanitized}
                        onCheckedChange={(checked) => setChkSanitized(checked === true)}
                        className="mt-0.5"
                      />
                      <span>
                        <strong>2. Data Confidentiality & Privacy:</strong> I confirm no real
                        confidential employer figures, secrets, or personal data remain in the
                        text or screenshots.
                      </span>
                    </label>

                    <label className="flex cursor-pointer items-start gap-3 text-sm text-slate-700">
                      <Checkbox
                        checked={chkPublish}
                        onCheckedChange={(checked) => setChkPublish(checked === true)}
                        className="mt-0.5"
                      />
                      <span>
                        <strong>3. Content Approval:</strong> I approve this exact edited case
                        study, attribution mode, and screenshots for Admin moderation and
                        publication.
                      </span>
                    </label>
                  </div>

                  <Button
                    type="button"
                    size="lg"
                    className="w-full"
                    disabled={!canSignConsent}
                    onClick={() => void handleConsentSubmit()}
                  >
                    {submittingConsent ? (
                      <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                    ) : (
                      <Send className="h-4 w-4" aria-hidden="true" />
                    )}
                    <span>
                      {data.status === "REVISION_REQUESTED"
                        ? "Re-Approve & Resubmit for Moderation"
                        : "Approve Content & Submit for Moderation"}
                    </span>
                  </Button>
                </CardContent>
              </Card>
            </div>

            {/* Right Sticky Guardrail Sidebar (4 cols) */}
            <div className="space-y-5 lg:sticky lg:top-20 lg:col-span-4 lg:self-start">
              {data.privacy_report ? (
                <PrivacySidebar
                  report={data.privacy_report}
                  masking={masking}
                  onMaskAll={() => void handleMaskAll()}
                  onMaskSingle={(id) => void handleMaskSingle(id)}
                />
              ) : null}

              {data.quality_evaluation ? (
                <QualityScoreCard
                  evaluation={data.quality_evaluation}
                  simulationMetadata={data.simulation_metadata}
                  scanning={scanning}
                  onRescan={() => void handleRescan()}
                />
              ) : null}
            </div>
          </div>

          <ImageRedactionModal
            open={redactingImage !== null}
            imageUrl={redactingImage?.url ?? null}
            caption={redactingImage?.caption}
            onClose={() => setRedactingImage(null)}
            onSaveFlattened={handleSaveRedactedBlob}
          />
        </>
      )}
    </div>
  );
}
