"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowLeft,
  CheckCircle2,
  Copy,
  ExternalLink,
  FileEdit,
  ShieldCheck,
  Undo2,
} from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { useToast } from "@/context/toast-context";
import {
  fetchSubmissionDetail,
  getErrorMessage,
  resolveAssetUrl,
  withdrawSubmission,
} from "@/lib/api";
import { formatIsoDate } from "@/lib/formatters";
import type { ScreenshotDTO, SubmissionFullDetailResponse } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { ConfirmDialog } from "@/components/shared/ConfirmDialog";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { PageHeader } from "@/components/shared/PageHeader";
import { RoleGuardCard } from "@/components/shared/RoleGuardCard";
import { SafeImage } from "@/components/shared/SafeImage";
import { ScreenshotLightbox } from "@/components/shared/ScreenshotLightbox";
import { StatusBadge } from "@/components/shared/StatusBadge";

const LIFECYCLE_STEPS = [
  "1. Draft & AI Prep",
  "2. Student Consent Signed",
  "3. Admin Moderation",
  "4. Published & Badge",
];

function resolveStepIndex(status: string): number {
  if (status === "DRAFT" || status === "AI_GENERATED") return 0;
  if (status === "PENDING_REVIEW" || status === "REVISION_REQUESTED") return 1;
  if (status === "APPROVED" || status === "REJECTED" || status === "UNPUBLISHED") return 2;
  if (status === "PUBLISHED") return 3;
  return 0;
}

export default function StudentSubmissionStatusPage(): React.JSX.Element {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const { personaKey, activePersona } = usePersona();
  const { pushToast } = useToast();

  const [data, setData] = useState<SubmissionFullDetailResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lightboxImage, setLightboxImage] = useState<ScreenshotDTO | null>(null);
  const [withdrawOpen, setWithdrawOpen] = useState(false);
  const [withdrawReason, setWithdrawReason] = useState("");
  const [withdrawing, setWithdrawing] = useState(false);

  const load = useCallback(async () => {
    if (activePersona.role !== "STUDENT" || !params.id) return;
    setLoading(true);
    setError(null);
    try {
      const detail = await fetchSubmissionDetail(personaKey, params.id);
      setData(detail);
    } catch (err) {
      setError(getErrorMessage(err, "Unable to load submission status."));
    } finally {
      setLoading(false);
    }
  }, [activePersona.role, params.id, personaKey]);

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

  const handleCopy = async (text: string, label: string) => {
    try {
      await navigator.clipboard.writeText(text);
      pushToast({ variant: "success", title: `${label} copied to clipboard` });
    } catch {
      pushToast({ variant: "error", title: "Could not access clipboard" });
    }
  };

  const handleWithdraw = async () => {
    if (!data) return;
    setWithdrawing(true);
    try {
      const res = await withdrawSubmission(
        personaKey,
        data.submission_id,
        withdrawReason.trim() || undefined
      );
      setWithdrawOpen(false);
      setWithdrawReason("");
      if (res.status === "DRAFT") {
        pushToast({
          variant: "info",
          title: "Submission withdrawn to Draft",
          description: "Editing is unlocked.",
        });
        router.push(`/student/submissions/${data.submission_id}/intake`);
      } else {
        pushToast({
          variant: "info",
          title: "Publishing consent revoked",
          description: "Your project has been removed from Public Showcase.",
        });
        await load();
      }
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Withdrawal failed",
        description: getErrorMessage(err),
      });
    } finally {
      setWithdrawing(false);
    }
  };

  const activeStep = data ? resolveStepIndex(data.status) : 0;

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <Link
        href="/student"
        className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden="true" />
        <span>Back to Student Dashboard</span>
      </Link>

      <PageHeader
        title={data?.generated_content?.selected_title || "Submission Status & Lifecycle"}
        description={
          data
            ? `${data.course_name} · ${data.industry_domain} · Revision #${data.revision_number}`
            : "Loading submission record..."
        }
        badge={data ? <StatusBadge status={data.status} /> : null}
        actions={
          data ? (
            <div className="flex flex-wrap gap-2">
              {data.status === "PUBLISHED" && data.publication ? (
                <Button asChild>
                  <Link href={`/showcase/${data.publication.public_slug}`}>
                    <ExternalLink className="h-4 w-4" aria-hidden="true" />
                    <span>View Live Public Showcase</span>
                  </Link>
                </Button>
              ) : null}
              {["AI_GENERATED", "REVISION_REQUESTED"].includes(data.status) ? (
                <Button asChild>
                  <Link href={`/student/submissions/${data.submission_id}/edit`}>
                    <FileEdit className="h-4 w-4" aria-hidden="true" />
                    <span>Open Editor & Re-Consent</span>
                  </Link>
                </Button>
              ) : null}
              {data.status === "DRAFT" ? (
                <Button asChild>
                  <Link href={`/student/submissions/${data.submission_id}/intake`}>
                    Continue Draft
                  </Link>
                </Button>
              ) : null}
              {data.status === "PENDING_REVIEW" ? (
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => setWithdrawOpen(true)}
                >
                  <Undo2 className="h-4 w-4" aria-hidden="true" />
                  <span>Withdraw to Draft</span>
                </Button>
              ) : null}
              {data.status === "PUBLISHED" ? (
                <Button
                  type="button"
                  variant="destructive"
                  onClick={() => setWithdrawOpen(true)}
                >
                  Revoke Consent & Unpublish
                </Button>
              ) : null}
            </div>
          ) : null
        }
      />

      {loading ? (
        <div className="space-y-4">
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-72 w-full" />
        </div>
      ) : error || !data ? (
        <ErrorBanner
          message={error ?? "Submission not found."}
          onRetry={() => void load()}
        />
      ) : (
        <>
          {/* 4-Step Lifecycle Stepper */}
          <Card>
            <CardContent className="pt-5">
              <ol className="grid gap-3 sm:grid-cols-4">
                {LIFECYCLE_STEPS.map((label, idx) => {
                  const completed = idx < activeStep || data.status === "PUBLISHED";
                  const current = idx === activeStep && data.status !== "PUBLISHED";
                  return (
                    <li
                      key={label}
                      className={`flex items-center gap-2 rounded-lg border px-3 py-2.5 text-xs font-medium ${
                        completed
                          ? "border-emerald-200 bg-emerald-50 text-emerald-800"
                          : current
                            ? "border-blue-300 bg-blue-50 text-blue-800"
                            : "border-slate-200 bg-slate-50 text-slate-500"
                      }`}
                    >
                      <CheckCircle2 className="h-4 w-4 shrink-0" aria-hidden="true" />
                      <span>{label}</span>
                    </li>
                  );
                })}
              </ol>
            </CardContent>
          </Card>

          {/* Contextual State Banner */}
          {data.status === "PENDING_REVIEW" ? (
            <div className="rounded-xl border border-blue-200 bg-blue-50 p-4 text-sm text-blue-900">
              Đang chờ Quản trị viên Datapot kiểm duyệt (thời gian phản hồi mục tiêu ≤ 48 giờ làm
              việc). Nội dung được khóa tạm thời trong quá trình kiểm duyệt.
            </div>
          ) : null}

          {data.status === "REJECTED" ? (
            <div className="space-y-2 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-900">
              <p className="font-semibold">Submission Rejected</p>
              <p>{data.latest_feedback}</p>
              <Button variant="secondary" size="sm" asChild className="mt-2">
                <Link href="/student/new">Start a New Project Submission</Link>
              </Button>
            </div>
          ) : null}

          {data.status === "PUBLISHED" && data.generated_content && data.publication ? (
            <div className="flex flex-col gap-3 rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-emerald-900 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <p className="text-sm font-semibold">
                  Chúc mừng! Dự án đã xuất bản và bạn đã nhận Huy hiệu {data.publication.badge_code} (+100 điểm).
                </p>
                <p className="text-xs text-emerald-800">
                  Public URL: /showcase/{data.publication.public_slug}
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                <Button
                  type="button"
                  size="sm"
                  variant="secondary"
                  onClick={() =>
                    void handleCopy(
                      `${window.location.origin}/showcase/${data.publication?.public_slug}`,
                      "Portfolio link"
                    )
                  }
                >
                  <Copy className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>Copy Link</span>
                </Button>
                <Button
                  type="button"
                  size="sm"
                  variant="secondary"
                  onClick={() =>
                    void handleCopy(
                      data.generated_content?.social_caption ?? "",
                      "Social post caption"
                    )
                  }
                >
                  <Copy className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>Copy Social Post</span>
                </Button>
              </div>
            </div>
          ) : null}

          <div className="grid gap-6 lg:grid-cols-12">
            {/* Read-Only Showcase Snapshot (7 cols) */}
            <div className="space-y-5 lg:col-span-7">
              <Card>
                <CardHeader>
                  <CardTitle>Submitted Showcase Snapshot</CardTitle>
                  <CardDescription>
                    Read-only record of your project narrative and sanitized screenshots.
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4 text-sm text-slate-700">
                  {data.generated_content ? (
                    <>
                      <div>
                        <p className="text-xs font-semibold uppercase text-slate-500">
                          Executive Summary
                        </p>
                        <p className="mt-1">{data.generated_content.executive_summary}</p>
                      </div>
                      <div>
                        <p className="text-xs font-semibold uppercase text-slate-500">
                          Business Challenge
                        </p>
                        <p className="mt-1">{data.generated_content.challenge_section}</p>
                      </div>
                      <div>
                        <p className="text-xs font-semibold uppercase text-slate-500">
                          Technical Solution
                        </p>
                        <p className="mt-1">{data.generated_content.solution_section}</p>
                      </div>
                      <div>
                        <p className="text-xs font-semibold uppercase text-slate-500">
                          Key Insights
                        </p>
                        <p className="mt-1">{data.generated_content.insights_section}</p>
                      </div>
                    </>
                  ) : (
                    <p className="text-slate-500">
                      Simulated AI content has not been generated yet.
                    </p>
                  )}

                  {data.screenshots.length > 0 ? (
                    <div className="grid gap-3 pt-2 sm:grid-cols-2">
                      {data.screenshots.map((shot) => (
                        <button
                          key={shot.id}
                          type="button"
                          onClick={() => setLightboxImage(shot)}
                          className="overflow-hidden rounded-lg border border-slate-200 text-left hover:border-blue-400"
                        >
                          <div className="aspect-[16/10] bg-slate-100">
                            <SafeImage
                              src={resolveAssetUrl(shot.url, personaKey)}
                              alt={shot.caption}
                              className="h-full w-full object-cover"
                              fallbackLabel="Preview unavailable"
                            />
                          </div>
                          <p className="truncate p-2 text-xs text-slate-600">{shot.caption}</p>
                        </button>
                      ))}
                    </div>
                  ) : null}
                </CardContent>
              </Card>
            </div>

            {/* Right Sidebar: Consent Receipt + Audit Timeline (5 cols) */}
            <div className="space-y-5 lg:col-span-5">
              <Card className="border-emerald-200 bg-emerald-50/40">
                <CardHeader className="pb-3">
                  <div className="flex items-center gap-2">
                    <ShieldCheck className="h-4 w-4 text-emerald-700" aria-hidden="true" />
                    <CardTitle>Student Consent Receipt</CardTitle>
                  </div>
                </CardHeader>
                <CardContent className="space-y-2 text-xs text-slate-700">
                  {data.active_consent ? (
                    <>
                      <div className="flex items-center justify-between">
                        <span>Consent Version</span>
                        <Badge variant="emeraldSolid">
                          v{data.active_consent.consent_version} (Active)
                        </Badge>
                      </div>
                      <div className="flex items-center justify-between">
                        <span>Attribution Mode</span>
                        <span className="font-medium">
                          {data.active_consent.approved_attribution_mode}
                        </span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span>Signed At</span>
                        <span>{formatIsoDate(data.active_consent.consented_at)}</span>
                      </div>
                      <div className="pt-1">
                        <span className="text-slate-500">Content SHA-256 Hash:</span>
                        <p className="mt-0.5 break-all rounded bg-white px-2 py-1 font-mono text-[11px]">
                          {data.active_consent.approved_content_hash}
                        </p>
                      </div>
                    </>
                  ) : (
                    <p className="text-slate-600">
                      No active consent record (pending signing or withdrawn).
                    </p>
                  )}
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-3">
                  <CardTitle>Workflow Timeline</CardTitle>
                </CardHeader>
                <CardContent>
                  <ol className="space-y-3 text-xs">
                    {data.moderation_history.map((ev) => (
                      <li
                        key={ev.id}
                        className="border-l-2 border-slate-200 pl-3"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-1">
                          <span className="font-semibold text-slate-900">{ev.action}</span>
                          <span className="text-[11px] text-slate-500">
                            {formatIsoDate(ev.created_at)}
                          </span>
                        </div>
                        <p className="text-slate-600">
                          {ev.actor_name} ({ev.actor_role}) ·{" "}
                          <span className="font-mono">
                            {ev.from_status ?? "NEW"} → {ev.to_status}
                          </span>
                        </p>
                        {ev.note ? (
                          <p className="mt-1 text-slate-500">{ev.note}</p>
                        ) : null}
                      </li>
                    ))}
                  </ol>
                </CardContent>
              </Card>
            </div>
          </div>

          <ScreenshotLightbox
            screenshot={lightboxImage}
            onClose={() => setLightboxImage(null)}
          />

          <ConfirmDialog
            open={withdrawOpen}
            onOpenChange={setWithdrawOpen}
            title={
              data.status === "PUBLISHED"
                ? "Revoke Publishing Consent & Unpublish?"
                : "Withdraw Submission to Draft?"
            }
            description={
              data.status === "PUBLISHED"
                ? "This immediately removes your project from the Public Showcase and revokes publishing consent."
                : "Your submission will leave the Admin Moderation Queue and unlock for editing."
            }
            confirmLabel={
              data.status === "PUBLISHED"
                ? "Revoke Consent & Unpublish"
                : "Withdraw to Draft"
            }
            variant={data.status === "PUBLISHED" ? "destructive" : "default"}
            loading={withdrawing}
            onConfirm={handleWithdraw}
          >
            <Textarea
              rows={2}
              placeholder="Optional reason..."
              value={withdrawReason}
              onChange={(e) => setWithdrawReason(e.target.value)}
            />
          </ConfirmDialog>
        </>
      )}
    </div>
  );
}
