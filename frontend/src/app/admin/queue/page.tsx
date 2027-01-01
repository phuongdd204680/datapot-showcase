"use client";

import React, { Suspense, useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { RotateCcw } from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { fetchAdminQueue, getErrorMessage } from "@/lib/api";
import { COURSE_OPTIONS } from "@/lib/constants";
import { COURSE_LABELS, formatIsoDate } from "@/lib/formatters";
import type { ModerationQueueItemDTO } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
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
import { StatusBadge } from "@/components/shared/StatusBadge";

const STATUS_TABS = [
  { value: "ALL", label: "All" },
  { value: "PENDING_REVIEW", label: "Pending Review" },
  { value: "APPROVED", label: "Approved" },
  { value: "REVISION_REQUESTED", label: "Needs Revision" },
  { value: "PUBLISHED", label: "Published" },
  { value: "REJECTED", label: "Rejected" },
  { value: "UNPUBLISHED", label: "Unpublished" },
];

function ModerationQueueContent(): React.JSX.Element {
  const searchParams = useSearchParams();
  const { personaKey, activePersona } = usePersona();

  const [statusFilter, setStatusFilter] = useState<string>(
    searchParams.get("status") || "PENDING_REVIEW"
  );
  const [courseFilter, setCourseFilter] = useState<string>("ALL");
  const [cohortFilter, setCohortFilter] = useState<string>("ALL");
  const [riskFilter, setRiskFilter] = useState<string>(
    searchParams.get("risk") || "ALL"
  );
  const [sortOrder, setSortOrder] = useState<string>("oldest_first");

  const [items, setItems] = useState<ModerationQueueItemDTO[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (activePersona.role !== "ADMIN") return;
    setLoading(true);
    setError(null);
    try {
      const res = await fetchAdminQueue(personaKey, {
        status: statusFilter !== "ALL" ? statusFilter : undefined,
        course_code: courseFilter !== "ALL" ? courseFilter : undefined,
        cohort_type: cohortFilter !== "ALL" ? cohortFilter : undefined,
        privacy_risk_level: riskFilter !== "ALL" ? riskFilter : undefined,
        sort: sortOrder,
      });
      setItems(res.items);
    } catch (err) {
      setError(getErrorMessage(err, "Unable to load moderation queue."));
    } finally {
      setLoading(false);
    }
  }, [activePersona.role, cohortFilter, courseFilter, personaKey, riskFilter, sortOrder, statusFilter]);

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

  const resetFilters = () => {
    setStatusFilter("ALL");
    setCourseFilter("ALL");
    setCohortFilter("ALL");
    setRiskFilter("ALL");
    setSortOrder("oldest_first");
  };

  return (
    <div className="space-y-6">
      <AdminSubNav />

      <PageHeader
        title="Moderation Queue"
        description="Triage student submissions by workflow status, course track, corporate cohort, and privacy risk."
        badge={<Badge variant="blue">{items.length} item(s)</Badge>}
      />

      {/* Quick Status Tabs */}
      <div className="flex flex-wrap gap-1.5">
        {STATUS_TABS.map((tab) => (
          <Button
            key={tab.value}
            type="button"
            size="sm"
            variant={statusFilter === tab.value ? "default" : "secondary"}
            onClick={() => setStatusFilter(tab.value)}
          >
            {tab.label}
          </Button>
        ))}
      </div>

      {/* Multi-Facet Filter Toolbar */}
      <div className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:grid-cols-2 lg:grid-cols-5">
        <Select value={courseFilter} onValueChange={setCourseFilter}>
          <SelectTrigger aria-label="Filter by course">
            <SelectValue placeholder="Course Track" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="ALL">All Courses</SelectItem>
            {COURSE_OPTIONS.map((c) => (
              <SelectItem key={c.code} value={c.code}>
                {c.shortName}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select value={cohortFilter} onValueChange={setCohortFilter}>
          <SelectTrigger aria-label="Filter by cohort">
            <SelectValue placeholder="Cohort Type" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="ALL">All Cohorts</SelectItem>
            <SelectItem value="OPEN">Open Class</SelectItem>
            <SelectItem value="CORPORATE">Corporate B2B</SelectItem>
          </SelectContent>
        </Select>

        <Select value={riskFilter} onValueChange={setRiskFilter}>
          <SelectTrigger aria-label="Filter by privacy risk">
            <SelectValue placeholder="Privacy Risk" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="ALL">All Privacy Levels</SelectItem>
            <SelectItem value="HIGH">HIGH Risk</SelectItem>
            <SelectItem value="MEDIUM">MEDIUM Risk</SelectItem>
            <SelectItem value="LOW">LOW Risk</SelectItem>
          </SelectContent>
        </Select>

        <Select value={sortOrder} onValueChange={setSortOrder}>
          <SelectTrigger aria-label="Sort order">
            <SelectValue placeholder="Sort Order" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="oldest_first">Oldest Waiting First</SelectItem>
            <SelectItem value="newest_first">Newest Updated</SelectItem>
            <SelectItem value="highest_quality">Highest Quality Score</SelectItem>
          </SelectContent>
        </Select>

        <Button type="button" variant="secondary" onClick={resetFilters}>
          <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
          <span>Reset Filters</span>
        </Button>
      </div>

      {error ? <ErrorBanner message={error} onRetry={() => void load()} /> : null}

      {loading ? (
        <Skeleton className="h-64 w-full" />
      ) : items.length === 0 ? (
        <Card className="p-8 text-center">
          <p className="text-sm font-medium text-slate-800">
            Không có bài gửi nào khớp bộ lọc hiện tại.
          </p>
          <div className="mt-3 flex justify-center gap-2">
            <Button type="button" variant="secondary" size="sm" onClick={resetFilters}>
              Show All Submissions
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
              <TableHead>Consent</TableHead>
              <TableHead>Status</TableHead>
              <TableHead className="text-right">Action</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {items.map((item) => (
              <TableRow key={item.submission_id}>
                <TableCell>
                  <div className="max-w-xs space-y-0.5">
                    <p className="truncate font-medium text-slate-900">
                      {item.selected_title || "Untitled Draft"}
                    </p>
                    <p className="text-xs text-slate-500">
                      {COURSE_LABELS[item.course_code]} ·{" "}
                      {formatIsoDate(item.submitted_at || item.updated_at)}
                    </p>
                  </div>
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
                <TableCell className="font-mono text-xs text-slate-600">
                  {item.consent_version ? `v${item.consent_version}` : "None"}
                </TableCell>
                <TableCell>
                  <StatusBadge status={item.status} />
                </TableCell>
                <TableCell className="text-right">
                  <Button size="sm" variant="secondary" asChild>
                    <Link href={`/admin/submissions/${item.submission_id}`}>
                      {item.status === "PENDING_REVIEW" ? "Inspect & Moderate" : "Inspect"}
                    </Link>
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </div>
  );
}

export default function AdminModerationQueuePage(): React.JSX.Element {
  return (
    <Suspense fallback={<Skeleton className="h-72 w-full" />}>
      <ModerationQueueContent />
    </Suspense>
  );
}
