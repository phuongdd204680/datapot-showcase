"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, ShieldAlert } from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { fetchAdminQueue, fetchAdminStats, getErrorMessage } from "@/lib/api";
import { COURSE_LABELS, SUBMISSION_STATUS_LABELS, formatIsoDate } from "@/lib/formatters";
import type {
  AdminStatsResponse,
  ModerationQueueItemDTO,
  SubmissionStatus,
} from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { AdminSubNav } from "@/components/admin/AdminSubNav";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { PageHeader } from "@/components/shared/PageHeader";
import { PrivacyRiskBadge } from "@/components/shared/PrivacyRiskBadge";
import { RoleGuardCard } from "@/components/shared/RoleGuardCard";

const FUNNEL_ORDER: SubmissionStatus[] = [
  "DRAFT",
  "AI_GENERATED",
  "PENDING_REVIEW",
  "REVISION_REQUESTED",
  "APPROVED",
  "PUBLISHED",
  "REJECTED",
  "UNPUBLISHED",
];

export default function AdminOverviewPage(): React.JSX.Element {
  const { personaKey, activePersona } = usePersona();
  const [stats, setStats] = useState<AdminStatsResponse | null>(null);
  const [urgentQueue, setUrgentQueue] = useState<ModerationQueueItemDTO[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (activePersona.role !== "ADMIN") return;
    setLoading(true);
    setError(null);
    try {
      const [statsRes, queueRes] = await Promise.all([
        fetchAdminStats(personaKey),
        fetchAdminQueue(personaKey, {
          status: "PENDING_REVIEW",
          sort: "oldest_first",
          limit: 5,
        }),
      ]);
      setStats(statsRes);
      setUrgentQueue(queueRes.items);
    } catch (err) {
      setError(getErrorMessage(err, "Unable to load Admin Overview."));
    } finally {
      setLoading(false);
    }
  }, [activePersona.role, personaKey]);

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

  const maxFunnel = stats
    ? Math.max(1, ...Object.values(stats.funnel_by_status))
    : 1;
  const maxCoursePublished = stats
    ? Math.max(1, ...stats.published_by_course.map((c) => c.published_count))
    : 1;

  return (
    <div className="space-y-6">
      <AdminSubNav />

      <PageHeader
        title="Admin Overview & Governance Analytics"
        description="Real-time moderation queue health, privacy risk monitoring, and course publication breakdown."
        actions={
          <Button asChild>
            <Link href="/admin/queue?status=PENDING_REVIEW">
              <span>
                Open Moderation Queue ({stats?.overview_kpis.pending_review_count ?? 0} Pending)
              </span>
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </Link>
          </Button>
        }
      />

      {error ? <ErrorBanner message={error} onRetry={() => void load()} /> : null}

      {/* 5 Clickable KPI Filter Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {loading || !stats ? (
          Array.from({ length: 5 }).map((_, i) => (
            <Card key={i}>
              <CardHeader className="pb-2">
                <Skeleton className="h-4 w-24" />
              </CardHeader>
              <CardContent>
                <Skeleton className="h-8 w-14" />
              </CardContent>
            </Card>
          ))
        ) : (
          <>
            <Link href="/admin/queue?status=PENDING_REVIEW" className="block">
              <Card className="h-full border-l-4 border-l-blue-600 transition-colors hover:border-blue-300">
                <CardHeader className="pb-2">
                  <CardDescription>Pending Review</CardDescription>
                  <CardTitle className="font-mono text-3xl font-bold text-blue-700">
                    {stats.overview_kpis.pending_review_count}
                  </CardTitle>
                </CardHeader>
                <CardContent className="text-xs text-slate-500">
                  Awaiting moderator triage
                </CardContent>
              </Card>
            </Link>

            <Link href="/admin/queue?status=APPROVED" className="block">
              <Card className="h-full transition-colors hover:border-blue-300">
                <CardHeader className="pb-2">
                  <CardDescription>Approved (Ready)</CardDescription>
                  <CardTitle className="font-mono text-3xl font-bold text-emerald-700">
                    {stats.overview_kpis.approved_ready_count}
                  </CardTitle>
                </CardHeader>
                <CardContent className="text-xs text-slate-500">
                  Cleared for publication
                </CardContent>
              </Card>
            </Link>

            <Link href="/admin/queue?status=REVISION_REQUESTED" className="block">
              <Card className="h-full transition-colors hover:border-blue-300">
                <CardHeader className="pb-2">
                  <CardDescription>Revision Requested</CardDescription>
                  <CardTitle className="font-mono text-3xl font-bold text-amber-700">
                    {stats.overview_kpis.revision_requested_count}
                  </CardTitle>
                </CardHeader>
                <CardContent className="text-xs text-slate-500">
                  Returned to student
                </CardContent>
              </Card>
            </Link>

            <Link href="/admin/queue?status=PUBLISHED" className="block">
              <Card className="h-full transition-colors hover:border-blue-300">
                <CardHeader className="pb-2">
                  <CardDescription>Published Showcases</CardDescription>
                  <CardTitle className="font-mono text-3xl font-bold text-slate-900">
                    {stats.overview_kpis.published_count}
                  </CardTitle>
                </CardHeader>
                <CardContent className="text-xs text-slate-500">
                  Live on Public Gallery
                </CardContent>
              </Card>
            </Link>

            <Link href="/admin/queue?risk=HIGH" className="block">
              <Card
                className={`h-full transition-colors hover:border-red-300 ${
                  stats.overview_kpis.high_privacy_risk_open_count > 0
                    ? "border-l-4 border-l-red-600"
                    : ""
                }`}
              >
                <CardHeader className="pb-2">
                  <CardDescription>High Privacy Risk</CardDescription>
                  <CardTitle className="font-mono text-3xl font-bold text-red-700">
                    {stats.overview_kpis.high_privacy_risk_open_count}
                  </CardTitle>
                </CardHeader>
                <CardContent className="text-xs text-slate-500">
                  Open drafts with critical alerts
                </CardContent>
              </Card>
            </Link>
          </>
        )}
      </div>

      {/* Analytics Row: 7/5 Split */}
      {stats ? (
        <div className="grid gap-6 lg:grid-cols-12">
          <Card className="lg:col-span-7">
            <CardHeader>
              <CardTitle>Submission Lifecycle Funnel (8 States)</CardTitle>
              <CardDescription>
                Live distribution of all submissions across formal state machine stages.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {FUNNEL_ORDER.map((st) => {
                const count = stats.funnel_by_status[st] ?? 0;
                const pct = Math.round((count / maxFunnel) * 100);
                return (
                  <div key={st} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-medium text-slate-700">
                        {SUBMISSION_STATUS_LABELS[st]}
                      </span>
                      <span className="font-mono font-semibold text-slate-900">{count}</span>
                    </div>
                    <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-100">
                      <div
                        className={`h-full rounded-full ${
                          st === "PUBLISHED"
                            ? "bg-emerald-500"
                            : st === "PENDING_REVIEW"
                              ? "bg-blue-600"
                              : st === "REJECTED"
                                ? "bg-red-500"
                                : st === "REVISION_REQUESTED"
                                  ? "bg-amber-500"
                                  : "bg-slate-400"
                        }`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </CardContent>
          </Card>

          <div className="space-y-6 lg:col-span-5">
            <Card>
              <CardHeader>
                <CardTitle>Published by Course Track</CardTitle>
                <CardDescription>Live count of publicly visible showcases per track.</CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                {stats.published_by_course.map((course) => {
                  const pct = Math.round(
                    (course.published_count / maxCoursePublished) * 100
                  );
                  return (
                    <div key={course.course_code} className="space-y-1">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-medium text-slate-700">
                          {COURSE_LABELS[course.course_code]}
                        </span>
                        <span className="font-mono font-semibold text-slate-900">
                          {course.published_count}
                        </span>
                      </div>
                      <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
                        <div
                          className="h-full rounded-full bg-violet-600"
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </CardContent>
            </Card>

            <Card className="border-emerald-200 bg-emerald-50/40">
              <CardHeader className="pb-2">
                <div className="flex items-center gap-2">
                  <ShieldAlert className="h-4 w-4 text-emerald-700" aria-hidden="true" />
                  <CardTitle>Governance Health</CardTitle>
                </div>
              </CardHeader>
              <CardContent className="grid grid-cols-3 gap-3 pt-2 text-center">
                <div className="rounded-lg border border-emerald-200 bg-white p-2.5">
                  <p className="font-mono text-lg font-bold text-slate-900">
                    {stats.governance_metrics.approval_rate_percent}%
                  </p>
                  <p className="text-[11px] text-slate-500">Approval Rate</p>
                </div>
                <div className="rounded-lg border border-emerald-200 bg-white p-2.5">
                  <p className="font-mono text-lg font-bold text-slate-900">
                    {stats.governance_metrics.average_published_quality_score}
                  </p>
                  <p className="text-[11px] text-slate-500">Avg Quality</p>
                </div>
                <div className="rounded-lg border border-emerald-200 bg-white p-2.5">
                  <p className="font-mono text-lg font-bold text-violet-700">
                    {stats.governance_metrics.total_sensitive_findings_masked}
                  </p>
                  <p className="text-[11px] text-slate-500">PII Masked</p>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      ) : null}

      {/* Oldest Pending Review Preview Table */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-slate-900">
            Oldest Pending Review (Action Needed)
          </h2>
          <Button variant="ghost" size="sm" asChild>
            <Link href="/admin/queue?status=PENDING_REVIEW">View Full Queue →</Link>
          </Button>
        </div>

        {loading ? (
          <Skeleton className="h-44 w-full" />
        ) : urgentQueue.length === 0 ? (
          <Card className="border-emerald-200 bg-emerald-50/50 p-6 text-center">
            <div className="mx-auto mb-2 flex h-10 w-10 items-center justify-center rounded-full bg-emerald-100 text-emerald-700">
              <CheckCircle2 className="h-5 w-5" aria-hidden="true" />
            </div>
            <p className="text-sm font-semibold text-emerald-900">
              Tất cả bài gửi đang chờ đã được xử lý!
            </p>
            <div className="mt-3 flex justify-center gap-2">
              <Button size="sm" variant="secondary" asChild>
                <Link href="/admin/queue">Browse All Submissions</Link>
              </Button>
              <Button size="sm" asChild>
                <Link href="/">View Public Showcase</Link>
              </Button>
            </div>
          </Card>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Project</TableHead>
                <TableHead>Student & Cohort</TableHead>
                <TableHead>Privacy</TableHead>
                <TableHead>Score</TableHead>
                <TableHead>Submitted</TableHead>
                <TableHead className="text-right">Action</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {urgentQueue.map((item) => (
                <TableRow key={item.submission_id}>
                  <TableCell>
                    <p className="max-w-xs truncate font-medium text-slate-900">
                      {item.selected_title || "Untitled Submission"}
                    </p>
                    <p className="text-xs text-slate-500">
                      {COURSE_LABELS[item.course_code]}
                    </p>
                  </TableCell>
                  <TableCell>
                    <p className="text-sm font-medium text-slate-800">{item.student_name}</p>
                    <Badge
                      variant={item.cohort_type === "CORPORATE" ? "blue" : "neutral"}
                      className="mt-0.5 text-[10px]"
                    >
                      {item.cohort_type} · {item.cohort_code}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    <PrivacyRiskBadge level={item.privacy_risk_level} />
                  </TableCell>
                  <TableCell className="font-mono text-xs font-semibold">
                    {item.quality_score}/100
                  </TableCell>
                  <TableCell className="text-xs text-slate-500">
                    {item.submitted_at ? formatIsoDate(item.submitted_at) : "—"}
                  </TableCell>
                  <TableCell className="text-right">
                    <Button size="sm" asChild>
                      <Link href={`/admin/submissions/${item.submission_id}`}>
                        Inspect & Moderate
                      </Link>
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </div>
    </div>
  );
}
