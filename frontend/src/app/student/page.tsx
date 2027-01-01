"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  Award,
  ExternalLink,
  Plus,
  Trash2,
} from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { useToast } from "@/context/toast-context";
import {
  deleteDraftProject,
  fetchMyProjects,
  fetchStudentStats,
  getErrorMessage,
} from "@/lib/api";
import { COURSE_LABELS, formatIsoDate } from "@/lib/formatters";
import type { ProjectSummaryItem, StudentStatsResponse } from "@/lib/types";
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
import { ConfirmDialog } from "@/components/shared/ConfirmDialog";
import { EmptyStateCard } from "@/components/shared/EmptyStateCard";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { PageHeader } from "@/components/shared/PageHeader";
import { PrivacyRiskBadge } from "@/components/shared/PrivacyRiskBadge";
import { RoleGuardCard } from "@/components/shared/RoleGuardCard";
import { StatusBadge } from "@/components/shared/StatusBadge";

type FilterSlice = "ALL" | "ACTION" | "MODERATION" | "PUBLISHED";

export default function StudentDashboardPage(): React.JSX.Element {
  const { personaKey, activePersona } = usePersona();
  const { pushToast } = useToast();

  const [stats, setStats] = useState<StudentStatsResponse | null>(null);
  const [projects, setProjects] = useState<ProjectSummaryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filterSlice, setFilterSlice] = useState<FilterSlice>("ALL");
  const [deleteTarget, setDeleteTarget] = useState<ProjectSummaryItem | null>(null);
  const [deleting, setDeleting] = useState(false);

  const loadData = useCallback(async () => {
    if (activePersona.role !== "STUDENT") return;
    setLoading(true);
    setError(null);
    try {
      const [statsRes, projectsRes] = await Promise.all([
        fetchStudentStats(personaKey),
        fetchMyProjects(personaKey),
      ]);
      setStats(statsRes);
      setProjects(projectsRes.items);
    } catch (err) {
      setError(getErrorMessage(err, "Unable to load Student Dashboard."));
    } finally {
      setLoading(false);
    }
  }, [activePersona.role, personaKey]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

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

  const revisionItems = projects.filter((p) => p.status === "REVISION_REQUESTED");
  const filteredProjects = projects.filter((p) => {
    if (filterSlice === "ACTION") {
      return ["DRAFT", "AI_GENERATED", "REVISION_REQUESTED"].includes(p.status);
    }
    if (filterSlice === "MODERATION") {
      return ["PENDING_REVIEW", "APPROVED"].includes(p.status);
    }
    if (filterSlice === "PUBLISHED") {
      return p.status === "PUBLISHED";
    }
    return true;
  });

  const handleConfirmDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await deleteDraftProject(personaKey, deleteTarget.project_id);
      pushToast({ variant: "info", title: "Draft deleted" });
      setDeleteTarget(null);
      await loadData();
    } catch (err) {
      pushToast({
        variant: "error",
        title: "Could not delete draft",
        description: getErrorMessage(err),
      });
    } finally {
      setDeleting(false);
    }
  };

  const getPrimaryAction = (item: ProjectSummaryItem): { href: string; label: string } => {
    if (item.status === "DRAFT") {
      return {
        href: `/student/submissions/${item.submission_id}/intake`,
        label: "Continue Draft",
      };
    }
    if (item.status === "AI_GENERATED") {
      return {
        href: `/student/submissions/${item.submission_id}/edit`,
        label: "Review AI Draft",
      };
    }
    if (item.status === "REVISION_REQUESTED") {
      return {
        href: `/student/submissions/${item.submission_id}/edit`,
        label: "Fix Revision",
      };
    }
    return {
      href: `/student/submissions/${item.submission_id}`,
      label: "View Status",
    };
  };

  const pointsPct = stats
    ? Math.min(
        100,
        Math.round((stats.showcase_points / Math.max(1, stats.next_reward_tier_points)) * 100)
      )
    : 0;

  return (
    <div className="space-y-6">
      <PageHeader
        title={`Xin chào, ${stats?.student_name ?? activePersona.displayName}`}
        description="Quản lý sản phẩm học tập, kiểm tra an toàn dữ liệu và theo dõi tiến độ kiểm duyệt lên Góc sản phẩm học viên."
        badge={
          <Badge variant={activePersona.cohortType === "CORPORATE" ? "blue" : "neutral"}>
            {activePersona.cohortType === "CORPORATE" ? "Corporate Cohort" : "Open Cohort"}
          </Badge>
        }
        actions={
          <Button asChild>
            <Link href="/student/new">
              <Plus className="h-4 w-4" aria-hidden="true" />
              <span>Submit New Project</span>
            </Link>
          </Button>
        }
      />

      {error ? (
        <ErrorBanner message={error} onRetry={() => void loadData()} />
      ) : null}

      {/* 4 KPI Summary Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {loading || !stats ? (
          Array.from({ length: 4 }).map((_, i) => (
            <Card key={i}>
              <CardHeader className="pb-2">
                <Skeleton className="h-4 w-28" />
              </CardHeader>
              <CardContent>
                <Skeleton className="h-8 w-16" />
              </CardContent>
            </Card>
          ))
        ) : (
          <>
            <Card>
              <CardHeader className="pb-2">
                <CardDescription>Total Submissions</CardDescription>
                <CardTitle className="font-mono text-3xl font-bold">
                  {stats.total_submissions}
                </CardTitle>
              </CardHeader>
              <CardContent className="text-xs text-slate-500">
                All projects created in your portfolio
              </CardContent>
            </Card>

            <Card
              className={
                stats.action_required_count > 0 ? "border-l-4 border-l-amber-500" : ""
              }
            >
              <CardHeader className="pb-2">
                <CardDescription>Action Required</CardDescription>
                <CardTitle className="font-mono text-3xl font-bold text-amber-700">
                  {stats.action_required_count}
                </CardTitle>
              </CardHeader>
              <CardContent className="text-xs text-slate-500">
                Drafts, AI drafts, or revision requests
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardDescription>Published Showcases</CardDescription>
                <CardTitle className="font-mono text-3xl font-bold text-emerald-700">
                  {stats.published_count}
                </CardTitle>
              </CardHeader>
              <CardContent className="text-xs text-slate-500">
                Live on Góc sản phẩm học viên
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardDescription>Showcase Points</CardDescription>
                <CardTitle className="font-mono text-3xl font-bold text-violet-700">
                  {stats.showcase_points}
                </CardTitle>
              </CardHeader>
              <CardContent className="text-xs text-slate-500">
                {stats.earned_badges.length} verified badge(s) earned
              </CardContent>
            </Card>
          </>
        )}
      </div>

      {/* Conditional Revision Banner */}
      {revisionItems.length > 0 ? (
        <div className="flex flex-col gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-3">
            <AlertTriangle
              className="mt-0.5 h-5 w-5 shrink-0 text-amber-600"
              aria-hidden="true"
            />
            <div>
              <p className="text-sm font-semibold text-amber-900">
                {revisionItems.length} submission(s) need your revision before publication
              </p>
              <p className="mt-0.5 text-xs text-amber-800">
                {revisionItems[0].latest_feedback ?? "Moderator requested updates."}
              </p>
            </div>
          </div>
          <Button variant="warning" size="sm" asChild>
            <Link href={`/student/submissions/${revisionItems[0].submission_id}/edit`}>
              Open Editor & Fix Now
            </Link>
          </Button>
        </div>
      ) : null}

      {/* 8 / 4 Split: Submission History + Recognition Shelf */}
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="min-w-0 space-y-4 lg:col-span-8">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-semibold text-slate-900">Submission History</h2>
            <div className="flex flex-wrap gap-1.5">
              {(
                [
                  { id: "ALL", label: "All" },
                  { id: "ACTION", label: "Action Required" },
                  { id: "MODERATION", label: "In Moderation" },
                  { id: "PUBLISHED", label: "Published" },
                ] as const
              ).map((tab) => (
                <Button
                  key={tab.id}
                  type="button"
                  size="sm"
                  variant={filterSlice === tab.id ? "default" : "secondary"}
                  onClick={() => setFilterSlice(tab.id)}
                >
                  {tab.label}
                </Button>
              ))}
            </div>
          </div>

          {loading ? (
            <Card>
              <CardContent className="space-y-3 pt-5">
                {Array.from({ length: 4 }).map((_, i) => (
                  <Skeleton key={i} className="h-12 w-full" />
                ))}
              </CardContent>
            </Card>
          ) : projects.length === 0 ? (
            <EmptyStateCard
              title="Bạn chưa có dự án nào trên Góc sản phẩm học viên"
              description="Mô tả ngắn gọn bài toán, tải lên ảnh chụp Dashboard (đã che dữ liệu nhạy cảm) để AI mô phỏng hỗ trợ soạn bài và nhận Huy hiệu số Datapot."
              actionLabel="Submit Your First Project"
              actionHref="/student/new"
            />
          ) : filteredProjects.length === 0 ? (
            <Card className="p-6 text-center">
              <p className="text-sm text-slate-600">
                No submissions match the selected status filter.
              </p>
              <Button
                type="button"
                variant="secondary"
                size="sm"
                className="mt-3"
                onClick={() => setFilterSlice("ALL")}
              >
                Show All Submissions
              </Button>
            </Card>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Project</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Privacy</TableHead>
                  <TableHead>Score</TableHead>
                  <TableHead className="text-right">Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredProjects.map((item) => {
                  const primary = getPrimaryAction(item);
                  return (
                    <TableRow key={item.submission_id}>
                      <TableCell>
                        <div className="max-w-xs space-y-0.5">
                          <p className="truncate font-medium text-slate-900">
                            {item.selected_title || `Draft — ${item.industry_domain}`}
                          </p>
                          <p className="text-xs text-slate-500">
                            {COURSE_LABELS[item.course_code]} · Updated{" "}
                            {formatIsoDate(item.updated_at)}
                          </p>
                        </div>
                      </TableCell>
                      <TableCell>
                        <StatusBadge status={item.status} />
                      </TableCell>
                      <TableCell>
                        <PrivacyRiskBadge level={item.privacy_risk_level} />
                      </TableCell>
                      <TableCell className="font-mono text-xs font-semibold text-slate-700">
                        {item.quality_score}/100
                      </TableCell>
                      <TableCell className="text-right">
                        <div className="flex items-center justify-end gap-1.5">
                          <Button size="sm" variant="secondary" asChild>
                            <Link href={primary.href}>{primary.label}</Link>
                          </Button>
                          {item.status === "PUBLISHED" && item.public_slug ? (
                            <Button
                              size="sm"
                              variant="ghost"
                              aria-label="Open live public showcase"
                              asChild
                            >
                              <Link href={`/showcase/${item.public_slug}`}>
                                <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
                              </Link>
                            </Button>
                          ) : null}
                          {item.status === "DRAFT" ? (
                            <Button
                              type="button"
                              size="sm"
                              variant="ghost"
                              aria-label="Delete draft"
                              className="text-red-600 hover:bg-red-50 hover:text-red-700"
                              onClick={() => setDeleteTarget(item)}
                            >
                              <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                            </Button>
                          ) : null}
                        </div>
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          )}
        </div>

        {/* Earned Recognition Shelf */}
        <div className="min-w-0 space-y-4 lg:col-span-4">
          <Card className="border-violet-200">
            <CardHeader>
              <div className="flex items-center gap-2">
                <Award className="h-4 w-4 text-violet-600" aria-hidden="true" />
                <CardTitle>Earned Badges & Points</CardTitle>
              </div>
              <CardDescription>
                Digital Showcase Badges & +100 points are awarded once each project is published.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-1.5 rounded-lg border border-violet-200 bg-violet-50/50 p-3.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-medium text-violet-900">Next Reward Milestone</span>
                  <span className="font-mono font-semibold text-violet-700">
                    {stats?.showcase_points ?? 0} / {stats?.next_reward_tier_points ?? 300} pts
                  </span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-violet-100">
                  <div
                    className="h-full rounded-full bg-violet-600 transition-all"
                    style={{ width: `${pointsPct}%` }}
                  />
                </div>
              </div>

              {stats && stats.earned_badges.length > 0 ? (
                <ul className="space-y-2">
                  {stats.earned_badges.map((badge) => (
                    <li
                      key={badge.badge_code}
                      className="flex items-center justify-between gap-2 rounded-lg border border-slate-200 bg-white p-3"
                    >
                      <div>
                        <p className="text-xs font-semibold text-slate-900">
                          {badge.badge_name}
                        </p>
                        <p className="font-mono text-[11px] text-slate-500">
                          {badge.badge_code}
                        </p>
                      </div>
                      <Badge variant="purple">Verified</Badge>
                    </li>
                  ))}
                </ul>
              ) : (
                <div className="rounded-lg border border-dashed border-slate-200 p-4 text-center text-xs text-slate-500">
                  Huy hiệu số Datapot sẽ được cấp ngay khi dự án đầu tiên của bạn được duyệt đăng
                  lên Góc sản phẩm học viên.
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>

      <ConfirmDialog
        open={deleteTarget !== null}
        onOpenChange={(open) => !open && setDeleteTarget(null)}
        title="Delete Draft Project?"
        description="This permanently removes the draft notes and attached screenshots."
        confirmLabel="Delete Draft"
        variant="destructive"
        loading={deleting}
        onConfirm={handleConfirmDelete}
      />
    </div>
  );
}
