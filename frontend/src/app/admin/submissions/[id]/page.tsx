"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useSearchParams } from "next/navigation";
import {
  AlertTriangle,
  ArrowLeft,
  CheckCircle2,
  ExternalLink,
  Loader2,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Star,
} from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { useToast } from "@/context/toast-context";
import {
  adminApproveSubmission,
  adminPublishSubmission,
  adminRejectSubmission,
  adminRequestRevision,
  adminRestoreSubmission,
  adminToggleHighlight,
  adminUnpublishSubmission,
  fetchAdminSubmissionDetail,
  getErrorMessage,
  resolveAssetUrl,
  scanSubmissionPrivacy,
} from "@/lib/api";
import {
  QUICK_REVISION_TEMPLATES,
  REJECTION_REASON_OPTIONS,
  REVISION_REASON_OPTIONS,
} from "@/lib/constants";
import { formatIsoDate } from "@/lib/formatters";
import type { ScreenshotDTO, SubmissionFullDetailResponse } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { Switch } from "@/components/ui/switch";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import { AdminSubNav } from "@/components/admin/AdminSubNav";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { PageHeader } from "@/components/shared/PageHeader";
import { PrivacyRiskBadge } from "@/components/shared/PrivacyRiskBadge";
import { RoleGuardCard } from "@/components/shared/RoleGuardCard";
import { SafeImage } from "@/components/shared/SafeImage";
import { ScreenshotLightbox } from "@/components/shared/ScreenshotLightbox";
import { StatusBadge } from "@/components/shared/StatusBadge";
import { QualityScoreCard } from "@/components/student/QualityScoreCard";

type DecisionModalType = "revision" | "reject" | "unpublish" | "publish" | null;

export default function AdminSubmissionInspectorPage(): React.JSX.Element {
  const params = useParams<{ id: string }>();
  const searchParams = useSearchParams();
  const initialTab = searchParams.get("tab") === "privacy" ? "privacy" : "preview";
  const { personaKey, activePersona } = usePersona();
  const { pushToast } = useToast();

  const [data, setData] = useState<SubmissionFullDetailResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [compareRaw, setCompareRaw] = useState(true);
  const [lightboxImage, setLightboxImage] = useState<ScreenshotDTO | null>(null);

  const [actionBusy, setActionBusy] = useState(false);
  const [scanning, setScanning] = useState(false);
  const [modalType, setModalType] = useState<DecisionModalType>(null);
  const [reasonCategory, setReasonCategory] = useState("");
  const [decisionNote, setDecisionNote] = useState("");
  const [publishHighlighted, setPublishHighlighted] = useState(true);
  const [publishAtomic, setPublishAtomic] = useState(false);
  const [modalError, setModalError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (activePersona.role !== "ADMIN" || !params.id) return;
    setLoading(true);
    setError(null);
    try {
      const res = await fetchAdminSubmissionDetail(personaKey, params.id);
      setData(res);
    } catch (err) {
      setError(getErrorMessage(err, "Unable to load submission inspector."));
    } finally {
      setLoading(false);
    }
  }, [activePersona.role, params.id, personaKey]);

  useEffect(() => {
    void load();
  }, [load]);

  if (activePersona.role !== "ADMIN") {
    return (
      <RoleGuardCard
        requiredRole="ADMIN"
        recommendedPersonaKey="admin-mod-01"
        recommendedPersonaLabel="Admin Moderator Persona"
        workspaceName="Admin Moderation Dashboard"
      />
    );
  }

  const openModal = (type: DecisionModalType, atomic = false) => {
    setModalError(null);
    setDecisionNote("");
    setPublishAtomic(atomic);
    if (type === "revision") {
      setReasonCategory(REVISION_REASON_OPTIONS[0].value);
    } else if (type === "reject") {
      setReasonCategory(REJECTION_REASON_OPTIONS[0].value);
    } else if (type === "unpublish") {
      setReasonCategory("CLIENT_CONFIDENTIALITY_REQUEST");
    } else {
      setReasonCategory("");
    }
    setModalType(type);
  };

  const handleServerRescan = async () => {
    if (!params.id) return;
    setScanning(true);
    try {
      await scanSubmissionPrivacy(personaKey, params.id);
      pushToast({ variant: "info", title: "Server privacy scan refreshed" });
      await load();
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Privacy scan failed",
        description: getErrorMessage(err),
      });
    } finally {
      setScanning(false);
    }
  };

  const handleApproveOnly = async () => {
    if (!params.id) return;
    setActionBusy(true);
    try {
      await adminApproveSubmission(
        personaKey,
        params.id,
        "Verified quality, privacy compliance, and active student consent."
      );
      pushToast({
        variant: "success",
        title: "Submission approved",
        description: "Ready to publish to Góc sản phẩm học viên.",
      });
      await load();
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Approve failed",
        description: getErrorMessage(err),
      });
    } finally {
      setActionBusy(false);
    }
  };

  const handleToggleHighlight = async (nextVal: boolean) => {
    if (!params.id) return;
    setActionBusy(true);
    try {
      await adminToggleHighlight(personaKey, params.id, nextVal);
      pushToast({
        variant: "success",
        title: nextVal ? "Added to Featured Highlights" : "Removed from Featured Highlights",
      });
      await load();
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Could not update highlight",
        description: getErrorMessage(err),
      });
    } finally {
      setActionBusy(false);
    }
  };

  const handleRestore = async () => {
    if (!params.id) return;
    setActionBusy(true);
    try {
      await adminRestoreSubmission(
        personaKey,
        params.id,
        "Restored to APPROVED after verification."
      );
      pushToast({
        variant: "success",
        title: "Restored to APPROVED",
        description: "You can now publish this project again.",
      });
      await load();
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Restore blocked",
        description: getErrorMessage(err),
      });
    } finally {
      setActionBusy(false);
    }
  };

  const handleModalConfirm = async () => {
    if (!params.id || !modalType) return;
    setModalError(null);

    if (
      (modalType === "revision" || modalType === "reject") &&
      decisionNote.trim().length < 10
    ) {
      setModalError("Please provide at least 10 characters of constructive feedback/reason.");
      return;
    }
    if (modalType === "unpublish" && decisionNote.trim().length < 5) {
      setModalError("Please enter a takedown explanation (at least 5 characters).");
      return;
    }

    setActionBusy(true);
    try {
      if (modalType === "revision") {
        await adminRequestRevision(
          personaKey,
          params.id,
          reasonCategory,
          decisionNote.trim()
        );
        pushToast({
          variant: "info",
          title: "Revision requested",
          description: "Returned to student; prior consent invalidated.",
        });
      } else if (modalType === "reject") {
        await adminRejectSubmission(
          personaKey,
          params.id,
          reasonCategory,
          decisionNote.trim()
        );
        pushToast({
          variant: "info",
          title: "Submission rejected",
          description: "Marked as terminal REJECTED with audit explanation.",
        });
      } else if (modalType === "unpublish") {
        await adminUnpublishSubmission(
          personaKey,
          params.id,
          reasonCategory || "ADMIN_TAKEDOWN",
          decisionNote.trim()
        );
        pushToast({
          variant: "info",
          title: "Project unpublished",
          description: "Immediately removed from Public Showcase.",
        });
      } else if (modalType === "publish") {
        const pubRes = await adminPublishSubmission(personaKey, params.id, {
          is_highlighted: publishHighlighted,
          approve_and_publish: publishAtomic,
          note: decisionNote.trim() || undefined,
        });
        pushToast({
          variant: "success",
          title: "Published to Public Showcase!",
          description: pubRes.reward_issued_now
            ? `Digital badge ${pubRes.publication.badge_code} & +100 pts awarded.`
            : "Live on Góc sản phẩm học viên.",
        });
      }
      setModalType(null);
      await load();
    } catch (err) {
      setModalError(getErrorMessage(err));
    } finally {
      setActionBusy(false);
    }
  };

  const hasOpenCritical = (data?.privacy_report?.open_critical_count ?? 0) > 0;
  const hasActiveConsent = Boolean(
    data?.active_consent &&
      data.active_consent.is_active &&
      !data.active_consent.withdrawn_at
  );

  return (
    <div className="space-y-6">
      <AdminSubNav />

      <div className="flex flex-wrap items-center justify-between gap-2">
        <Link
          href="/admin/queue"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          <span>Back to Moderation Queue</span>
        </Link>
        {data?.status === "PUBLISHED" && data.publication ? (
          <Button variant="secondary" size="sm" asChild>
            <Link href={`/showcase/${data.publication.public_slug}`}>
              <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
              <span>View Live Public Page</span>
            </Link>
          </Button>
        ) : null}
      </div>

      <PageHeader
        title={data?.generated_content?.selected_title || "Moderation Inspector"}
        description={
          data
            ? `${data.student_name} (${data.cohort_type} · ${data.cohort_code}) · ${data.course_name} · Revision #${data.revision_number}`
            : "Loading submission..."
        }
        badge={
          data ? (
            <div className="flex flex-wrap items-center gap-1.5">
              <StatusBadge status={data.status} />
              {data.privacy_report ? (
                <PrivacyRiskBadge level={data.privacy_report.privacy_risk_level} />
              ) : null}
              <Badge variant={data.cohort_type === "CORPORATE" ? "blue" : "neutral"}>
                {data.cohort_type}
              </Badge>
            </div>
          ) : null
        }
      />

      {loading ? (
        <div className="grid gap-6 lg:grid-cols-12">
          <Skeleton className="h-[520px] lg:col-span-8" />
          <Skeleton className="h-[520px] lg:col-span-4" />
        </div>
      ) : error || !data ? (
        <ErrorBanner
          message={error ?? "Submission record not found."}
          onRetry={() => void load()}
        />
      ) : (
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Main 8-column Inspector Pane */}
          <div className="min-w-0 space-y-5 lg:col-span-8">
            <Tabs defaultValue={initialTab}>
              <div className="flex flex-wrap items-center justify-between gap-3">
                <TabsList>
                  <TabsTrigger value="preview">
                    Story & Visuals Preview
                  </TabsTrigger>
                  <TabsTrigger value="privacy">
                    Privacy Findings & Audit ({data.privacy_report?.findings.length ?? 0})
                  </TabsTrigger>
                </TabsList>

                <label className="flex cursor-pointer items-center gap-2 text-xs font-medium text-slate-700">
                  <Switch checked={compareRaw} onCheckedChange={setCompareRaw} />
                  <span>Compare Original Raw vs. Final Masked</span>
                </label>
              </div>

              {/* Tab 1: Story & Visuals Preview + Original vs Masked Comparison */}
              <TabsContent value="preview" className="space-y-5">
                {compareRaw ? (
                  <Card className="border-blue-200 bg-blue-50/20">
                    <CardHeader className="pb-3">
                      <CardTitle>Original Raw Notes vs. Final Showcase Content</CardTitle>
                      <CardDescription>
                        Verify factual faithfulness and confirm sensitive spans were properly
                        masked before publication. Admins cannot silently edit student prose.
                      </CardDescription>
                    </CardHeader>
                    <CardContent className="grid gap-4 md:grid-cols-2">
                      <div className="space-y-3 rounded-lg border border-slate-200 bg-slate-50 p-4 text-xs text-slate-700">
                        <Badge variant="neutral">Original Student Raw Notes</Badge>
                        <div>
                          <p className="font-semibold text-slate-900">Problem Note</p>
                          <p className="mt-1 leading-relaxed">{data.raw_problem_note}</p>
                        </div>
                        <div>
                          <p className="font-semibold text-slate-900">Approach Note</p>
                          <p className="mt-1 leading-relaxed">{data.raw_approach_note}</p>
                        </div>
                        <div>
                          <p className="font-semibold text-slate-900">Insights Note</p>
                          <p className="mt-1 leading-relaxed">{data.raw_insights_note}</p>
                        </div>
                      </div>

                      <div className="space-y-3 rounded-lg border border-emerald-200 bg-white p-4 text-xs text-slate-700">
                        <Badge variant="emerald">Final Masked / Edited Draft</Badge>
                        {data.generated_content ? (
                          <>
                            <div>
                              <p className="font-semibold text-slate-900">Challenge</p>
                              <p className="mt-1 leading-relaxed">
                                {data.generated_content.challenge_section}
                              </p>
                            </div>
                            <div>
                              <p className="font-semibold text-slate-900">Solution</p>
                              <p className="mt-1 leading-relaxed">
                                {data.generated_content.solution_section}
                              </p>
                            </div>
                            <div>
                              <p className="font-semibold text-slate-900">Insights</p>
                              <p className="mt-1 leading-relaxed">
                                {data.generated_content.insights_section}
                              </p>
                            </div>
                          </>
                        ) : (
                          <p className="text-slate-500">AI draft not generated yet.</p>
                        )}
                      </div>
                    </CardContent>
                  </Card>
                ) : null}

                {/* Full Public Case Study Preview */}
                <Card>
                  <CardHeader>
                    <CardTitle>Public Case-Study Preview</CardTitle>
                    <CardDescription>
                      Attribution Mode:{" "}
                      <strong className="text-slate-800">{data.attribution_mode}</strong> ·
                      Data Origin: <strong className="text-slate-800">{data.data_origin}</strong>
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4 text-sm leading-relaxed text-slate-700">
                    {data.generated_content ? (
                      <>
                        <div>
                          <h4 className="text-xs font-semibold uppercase text-slate-500">
                            Executive Summary
                          </h4>
                          <p className="mt-1">{data.generated_content.executive_summary}</p>
                        </div>
                        <div>
                          <h4 className="text-xs font-semibold uppercase text-slate-500">
                            Business Challenge
                          </h4>
                          <p className="mt-1">{data.generated_content.challenge_section}</p>
                        </div>
                        <div>
                          <h4 className="text-xs font-semibold uppercase text-slate-500">
                            Technical Solution
                          </h4>
                          <p className="mt-1">{data.generated_content.solution_section}</p>
                        </div>
                        <div>
                          <h4 className="text-xs font-semibold uppercase text-slate-500">
                            Key Insights
                          </h4>
                          <p className="mt-1">{data.generated_content.insights_section}</p>
                        </div>
                        <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                          <h4 className="text-xs font-semibold uppercase text-slate-500">
                            Social Caption
                          </h4>
                          <p className="mt-1 text-xs">{data.generated_content.social_caption}</p>
                        </div>
                      </>
                    ) : (
                      <p className="text-slate-500">No generated content yet.</p>
                    )}
                  </CardContent>
                </Card>

                {/* Zoomable Sanitized Screenshots */}
                <Card>
                  <CardHeader>
                    <CardTitle>
                      Sanitized Screenshots ({data.screenshots.length}) — Click to Zoom
                    </CardTitle>
                    <CardDescription>
                      Inspect every screenshot at full resolution to verify company logos,
                      emails, or confidential tables are redacted.
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="grid gap-3 sm:grid-cols-2">
                    {data.screenshots.length === 0 ? (
                      <p className="text-xs text-slate-500">No screenshots attached.</p>
                    ) : (
                      data.screenshots.map((shot) => (
                        <button
                          key={shot.id}
                          type="button"
                          onClick={() => setLightboxImage(shot)}
                          className="overflow-hidden rounded-lg border border-slate-200 text-left transition-colors hover:border-blue-400"
                        >
                          <div className="relative aspect-[16/10] bg-slate-100">
                            <SafeImage
                              src={resolveAssetUrl(shot.url, personaKey)}
                              alt={shot.caption}
                              className="h-full w-full object-cover"
                              fallbackLabel="Screenshot unavailable"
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
                          <p className="truncate p-2.5 text-xs font-medium text-slate-700">
                            {shot.caption}
                          </p>
                        </button>
                      ))
                    )}
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Tab 2: Privacy Findings Inspector (SCR-ADM-04) */}
              <TabsContent value="privacy" className="space-y-4">
                <Card>
                  <CardHeader className="flex flex-row items-start justify-between gap-3">
                    <div>
                      <CardTitle>Privacy Findings & Redaction Audit</CardTitle>
                      <CardDescription>
                        Complete log of OPEN and MASKED sensitive detections on this submission.
                      </CardDescription>
                    </div>
                    <Button
                      type="button"
                      variant="secondary"
                      size="sm"
                      disabled={scanning || !data.generated_content}
                      onClick={() => void handleServerRescan()}
                    >
                      <RefreshCw
                        className={`h-3.5 w-3.5 ${scanning ? "animate-spin" : ""}`}
                        aria-hidden="true"
                      />
                      <span>Re-Run Server Scan</span>
                    </Button>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {!data.privacy_report || data.privacy_report.findings.length === 0 ? (
                      <div className="flex items-center gap-2.5 rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800">
                        <CheckCircle2 className="h-5 w-5 text-emerald-600" aria-hidden="true" />
                        <span>
                          0 cảnh báo PII hoặc dữ liệu doanh nghiệp trên toàn bộ văn bản.
                        </span>
                      </div>
                    ) : (
                      <Table>
                        <TableHeader>
                          <TableRow>
                            <TableHead>Rule</TableHead>
                            <TableHead>Severity</TableHead>
                            <TableHead>Section</TableHead>
                            <TableHead>Replacement</TableHead>
                            <TableHead>Status</TableHead>
                          </TableRow>
                        </TableHeader>
                        <TableBody>
                          {data.privacy_report.findings.map((finding) => (
                            <TableRow key={finding.id}>
                              <TableCell className="font-mono text-xs font-semibold">
                                {finding.rule_code}
                              </TableCell>
                              <TableCell>
                                <Badge
                                  variant={finding.severity === "CRITICAL" ? "red" : "amber"}
                                >
                                  {finding.severity}
                                </Badge>
                              </TableCell>
                              <TableCell className="text-xs">{finding.field_name}</TableCell>
                              <TableCell className="text-xs text-slate-600">
                                {finding.replacement_token}
                              </TableCell>
                              <TableCell>
                                <Badge
                                  variant={
                                    finding.resolution_status === "MASKED"
                                      ? "emerald"
                                      : finding.resolution_status === "OPEN"
                                        ? "red"
                                        : "neutral"
                                  }
                                >
                                  {finding.resolution_status}
                                </Badge>
                              </TableCell>
                            </TableRow>
                          ))}
                        </TableBody>
                      </Table>
                    )}
                  </CardContent>
                </Card>
              </TabsContent>
            </Tabs>
          </div>

          {/* Right 4-column Governance & Moderation Decision Sidebar (SCR-ADM-05) */}
          <div className="min-w-0 space-y-5 lg:col-span-4">
            {/* Decision Action Card */}
            <Card className="border-blue-200">
              <CardHeader className="pb-3">
                <CardTitle>Moderation Decisions</CardTitle>
                <CardDescription>
                  State-machine governed actions enforced server-side.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-2.5">
                {data.status === "PENDING_REVIEW" ? (
                  <>
                    {!hasActiveConsent || hasOpenCritical ? (
                      <div className="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-800">
                        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
                        <span>
                          Approval blocked: active student consent and 0 open CRITICAL findings
                          are required.
                        </span>
                      </div>
                    ) : null}

                    <Button
                      type="button"
                      className="w-full"
                      disabled={actionBusy || !hasActiveConsent || hasOpenCritical}
                      onClick={() => openModal("publish", true)}
                    >
                      <Sparkles className="h-4 w-4" aria-hidden="true" />
                      <span>Approve & Publish...</span>
                    </Button>
                    <Button
                      type="button"
                      variant="secondary"
                      className="w-full"
                      disabled={actionBusy || !hasActiveConsent || hasOpenCritical}
                      onClick={() => void handleApproveOnly()}
                    >
                      Approve Only
                    </Button>
                    <Button
                      type="button"
                      variant="warning"
                      className="w-full"
                      disabled={actionBusy}
                      onClick={() => openModal("revision")}
                    >
                      Request Revision...
                    </Button>
                    <Button
                      type="button"
                      variant="destructive"
                      className="w-full"
                      disabled={actionBusy}
                      onClick={() => openModal("reject")}
                    >
                      Reject Submission...
                    </Button>
                  </>
                ) : data.status === "APPROVED" ? (
                  <>
                    <Button
                      type="button"
                      className="w-full"
                      disabled={actionBusy || !hasActiveConsent || hasOpenCritical}
                      onClick={() => openModal("publish", false)}
                    >
                      <Sparkles className="h-4 w-4" aria-hidden="true" />
                      <span>Publish to Public Showcase...</span>
                    </Button>
                    <Button
                      type="button"
                      variant="warning"
                      className="w-full"
                      disabled={actionBusy}
                      onClick={() => openModal("revision")}
                    >
                      Return for Revision...
                    </Button>
                  </>
                ) : data.status === "PUBLISHED" && data.publication ? (
                  <>
                    <div className="flex items-center justify-between rounded-lg border border-violet-200 bg-violet-50/50 p-3">
                      <div className="flex items-center gap-2 text-xs font-medium text-violet-900">
                        <Star className="h-4 w-4 text-violet-600" aria-hidden="true" />
                        <span>Featured Highlight</span>
                      </div>
                      <Switch
                        checked={data.publication.is_highlighted}
                        disabled={actionBusy}
                        onCheckedChange={(val) => void handleToggleHighlight(val)}
                      />
                    </div>
                    <Button
                      type="button"
                      variant="destructive"
                      className="w-full"
                      disabled={actionBusy}
                      onClick={() => openModal("unpublish")}
                    >
                      Unpublish / Takedown...
                    </Button>
                  </>
                ) : data.status === "UNPUBLISHED" ? (
                  hasActiveConsent ? (
                    <Button
                      type="button"
                      variant="secondary"
                      className="w-full"
                      disabled={actionBusy}
                      onClick={() => void handleRestore()}
                    >
                      Restore to Approved Queue
                    </Button>
                  ) : (
                    <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs text-slate-600">
                      Student publishing consent was revoked. Moderators cannot republish
                      without a new student submission & consent.
                    </div>
                  )
                ) : data.status === "REJECTED" ? (
                  <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-800">
                    <strong>Terminal State (REJECTED):</strong> Permanently closed and
                    ineligible for approval or publication.
                  </div>
                ) : (
                  <div className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900">
                    Học viên chưa ký xác nhận đồng ý đăng tải — Các nút Duyệt/Đăng bị khóa theo
                    quy tắc hệ thống.
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Verified Student Consent Receipt */}
            <Card className="border-emerald-200 bg-emerald-50/40">
              <CardHeader className="pb-3">
                <div className="flex items-center gap-2">
                  <ShieldCheck className="h-4 w-4 text-emerald-700" aria-hidden="true" />
                  <CardTitle>Verified Consent Receipt</CardTitle>
                </div>
              </CardHeader>
              <CardContent className="space-y-2 text-xs text-slate-700">
                {data.active_consent ? (
                  <>
                    <div className="flex items-center justify-between">
                      <span>Version</span>
                      <Badge variant="emeraldSolid">
                        v{data.active_consent.consent_version} Active
                      </Badge>
                    </div>
                    <div className="flex items-center justify-between">
                      <span>Attribution</span>
                      <span className="font-medium">
                        {data.active_consent.approved_attribution_mode}
                      </span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span>Signed At</span>
                      <span>{formatIsoDate(data.active_consent.consented_at)}</span>
                    </div>
                    <p className="break-all rounded bg-white px-2 py-1 font-mono text-[10px]">
                      SHA-256: {data.active_consent.approved_content_hash}
                    </p>
                  </>
                ) : (
                  <p className="text-slate-600">No active student consent on file.</p>
                )}
              </CardContent>
            </Card>

            {/* Quality Score Card */}
            {data.quality_evaluation ? (
              <QualityScoreCard
                evaluation={data.quality_evaluation}
                simulationMetadata={data.simulation_metadata}
              />
            ) : null}

            {/* Per-Submission Audit Timeline */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle>Audit Timeline</CardTitle>
              </CardHeader>
              <CardContent>
                <ol className="space-y-3 text-xs">
                  {data.moderation_history.map((ev) => (
                    <li key={ev.id} className="border-l-2 border-slate-200 pl-3">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-semibold text-slate-900">{ev.action}</span>
                        <span className="text-[10px] text-slate-500">
                          {formatIsoDate(ev.created_at)}
                        </span>
                      </div>
                      <p className="text-slate-600">
                        {ev.actor_name} ·{" "}
                        <span className="font-mono">
                          {ev.from_status ?? "NEW"} → {ev.to_status}
                        </span>
                      </p>
                      {ev.note ? <p className="mt-0.5 text-slate-500">{ev.note}</p> : null}
                    </li>
                  ))}
                </ol>
              </CardContent>
            </Card>
          </div>
        </div>
      )}

      {/* Structured Decision Modals (SCR-ADM-05) */}
      <Dialog
        open={modalType !== null}
        onOpenChange={(open) => !actionBusy && !open && setModalType(null)}
      >
        <DialogContent>
          <DialogHeader>
            <DialogTitle>
              {modalType === "revision"
                ? "Request Student Revision"
                : modalType === "reject"
                  ? "Reject Submission (Permanent)"
                  : modalType === "unpublish"
                    ? "Unpublish / Takedown Project"
                    : publishAtomic
                      ? "Approve & Publish to Public Showcase"
                      : "Publish to Public Showcase"}
            </DialogTitle>
            <DialogDescription>
              {modalType === "revision"
                ? "Returning this submission invalidates prior student consent; the student must edit and re-consent."
                : modalType === "reject"
                  ? "Rejected submissions are permanently closed and receive 0 badges/points."
                  : modalType === "unpublish"
                    ? "This immediately removes the project from the Public Showcase."
                    : "Verified consent and privacy compliance will be recorded on the public publication ledger."}
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-4">
            {modalError ? (
              <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
                {modalError}
              </div>
            ) : null}

            {modalType === "revision" || modalType === "reject" ? (
              <div className="space-y-1.5">
                <Label>Reason Category</Label>
                <Select value={reasonCategory} onValueChange={setReasonCategory}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {(modalType === "revision"
                      ? REVISION_REASON_OPTIONS
                      : REJECTION_REASON_OPTIONS
                    ).map((opt) => (
                      <SelectItem key={opt.value} value={opt.value}>
                        {opt.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            ) : null}

            {modalType === "revision" ? (
              <div className="space-y-1.5">
                <Label>Quick Vietnamese Feedback Templates</Label>
                <div className="flex flex-wrap gap-1.5">
                  {QUICK_REVISION_TEMPLATES.map((tpl) => (
                    <Button
                      key={tpl.label}
                      type="button"
                      variant="secondary"
                      size="sm"
                      className="h-7 text-[11px]"
                      onClick={() => setDecisionNote(tpl.text)}
                    >
                      {tpl.label}
                    </Button>
                  ))}
                </div>
              </div>
            ) : null}

            {modalType === "publish" ? (
              <label className="flex cursor-pointer items-center justify-between rounded-lg border border-violet-200 bg-violet-50/50 p-3">
                <div>
                  <p className="text-sm font-medium text-violet-900">
                    Feature in Project Highlights
                  </p>
                  <p className="text-xs text-violet-700">
                    Spotlight this project at the top of Góc sản phẩm học viên.
                  </p>
                </div>
                <Switch
                  checked={publishHighlighted}
                  onCheckedChange={setPublishHighlighted}
                />
              </label>
            ) : null}

            <div className="space-y-1.5">
              <Label htmlFor="decision_note">
                {modalType === "publish"
                  ? "Optional Publication Note"
                  : "Required Explanation / Feedback (min 10 chars)"}
              </Label>
              <Textarea
                id="decision_note"
                rows={4}
                value={decisionNote}
                onChange={(e) => setDecisionNote(e.target.value)}
                placeholder={
                  modalType === "publish"
                    ? "Optional internal moderator note..."
                    : "Provide clear, actionable feedback for the audit log and student..."
                }
              />
            </div>
          </div>

          <DialogFooter>
            <Button
              type="button"
              variant="secondary"
              disabled={actionBusy}
              onClick={() => setModalType(null)}
            >
              Cancel
            </Button>
            <Button
              type="button"
              variant={
                modalType === "reject" || modalType === "unpublish"
                  ? "destructive"
                  : modalType === "revision"
                    ? "warning"
                    : "default"
              }
              disabled={actionBusy}
              onClick={() => void handleModalConfirm()}
            >
              {actionBusy ? (
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              ) : null}
              <span>
                {modalType === "revision"
                  ? "Send Revision Request"
                  : modalType === "reject"
                    ? "Confirm Permanent Reject"
                    : modalType === "unpublish"
                      ? "Confirm Takedown"
                      : publishAtomic
                        ? "Approve & Publish"
                        : "Publish Project"}
              </span>
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <ScreenshotLightbox
        screenshot={lightboxImage}
        onClose={() => setLightboxImage(null)}
      />
    </div>
  );
}
