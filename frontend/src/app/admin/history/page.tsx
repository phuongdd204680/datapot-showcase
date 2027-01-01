"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { RotateCcw } from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { fetchAdminModerationHistory, getErrorMessage } from "@/lib/api";
import { formatIsoDate } from "@/lib/formatters";
import type { GlobalModerationHistoryItemDTO } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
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
import { RoleGuardCard } from "@/components/shared/RoleGuardCard";

const ACTION_OPTIONS = [
  "ALL",
  "CREATE_DRAFT",
  "RUN_AI",
  "SUBMIT_CONSENT",
  "WITHDRAW_TO_DRAFT",
  "APPROVE",
  "REQUEST_REVISION",
  "REJECT",
  "PUBLISH",
  "UNPUBLISH",
  "RESTORE_APPROVED",
  "TOGGLE_HIGHLIGHT",
];

export default function AdminModerationHistoryPage(): React.JSX.Element {
  const { personaKey, activePersona } = usePersona();
  const [events, setEvents] = useState<GlobalModerationHistoryItemDTO[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [actionFilter, setActionFilter] = useState("ALL");
  const [roleFilter, setRoleFilter] = useState("ALL");
  const [keyword, setKeyword] = useState("");

  const load = useCallback(async () => {
    if (activePersona.role !== "ADMIN") return;
    setLoading(true);
    setError(null);
    try {
      const res = await fetchAdminModerationHistory(personaKey, 150);
      setEvents(res.items);
    } catch (err) {
      setError(getErrorMessage(err, "Unable to load moderation history."));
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

  const filtered = events.filter((ev) => {
    if (actionFilter !== "ALL" && ev.action !== actionFilter) return false;
    if (roleFilter !== "ALL" && ev.actor_role !== roleFilter) return false;
    if (keyword.trim()) {
      const needle = keyword.trim().toLowerCase();
      const hay = `${ev.selected_title ?? ""} ${ev.project_slug} ${ev.actor_name} ${ev.note ?? ""}`.toLowerCase();
      if (!hay.includes(needle)) return false;
    }
    return true;
  });

  const reset = () => {
    setActionFilter("ALL");
    setRoleFilter("ALL");
    setKeyword("");
  };

  return (
    <div className="space-y-6">
      <AdminSubNav />

      <PageHeader
        title="Global Moderation Audit History"
        description="Immutable append-only ledger of all consent signings, approvals, revisions, rejections, and publications."
        badge={<Badge variant="neutral">{filtered.length} event(s)</Badge>}
      />

      <div className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:grid-cols-2 lg:grid-cols-4">
        <Input
          placeholder="Search title, actor, or note..."
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
        />
        <Select value={actionFilter} onValueChange={setActionFilter}>
          <SelectTrigger aria-label="Filter by action">
            <SelectValue placeholder="Action" />
          </SelectTrigger>
          <SelectContent>
            {ACTION_OPTIONS.map((act) => (
              <SelectItem key={act} value={act}>
                {act === "ALL" ? "All Actions" : act}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Select value={roleFilter} onValueChange={setRoleFilter}>
          <SelectTrigger aria-label="Filter by actor role">
            <SelectValue placeholder="Actor Role" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="ALL">All Roles</SelectItem>
            <SelectItem value="ADMIN">ADMIN</SelectItem>
            <SelectItem value="STUDENT">STUDENT</SelectItem>
          </SelectContent>
        </Select>
        <Button type="button" variant="secondary" onClick={reset}>
          <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
          <span>Reset Filters</span>
        </Button>
      </div>

      {error ? <ErrorBanner message={error} onRetry={() => void load()} /> : null}

      {loading ? (
        <Skeleton className="h-72 w-full" />
      ) : filtered.length === 0 ? (
        <Card className="p-8 text-center">
          <p className="text-sm text-slate-600">
            Không tìm thấy bản ghi kiểm duyệt phù hợp.
          </p>
          <Button type="button" variant="secondary" size="sm" className="mt-3" onClick={reset}>
            Reset Audit Filters
          </Button>
        </Card>
      ) : (
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Timestamp</TableHead>
              <TableHead>Submission</TableHead>
              <TableHead>Actor</TableHead>
              <TableHead>Action & Transition</TableHead>
              <TableHead>Note</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {filtered.map((ev) => (
              <TableRow key={ev.id}>
                <TableCell className="whitespace-nowrap text-xs text-slate-500">
                  {formatIsoDate(ev.created_at)}
                </TableCell>
                <TableCell>
                  <Link
                    href={`/admin/submissions/${ev.submission_id}`}
                    className="block max-w-xs truncate font-medium text-blue-600 hover:underline"
                  >
                    {ev.selected_title || ev.project_slug}
                  </Link>
                </TableCell>
                <TableCell>
                  <p className="text-xs font-medium text-slate-800">{ev.actor_name}</p>
                  <Badge
                    variant={ev.actor_role === "ADMIN" ? "purple" : "neutral"}
                    className="mt-0.5 text-[10px]"
                  >
                    {ev.actor_role}
                  </Badge>
                </TableCell>
                <TableCell>
                  <Badge variant="blue" className="font-mono text-[10px]">
                    {ev.action}
                  </Badge>
                  <p className="mt-1 font-mono text-[11px] text-slate-500">
                    {ev.from_status ?? "NEW"} → {ev.to_status}
                  </p>
                </TableCell>
                <TableCell className="max-w-sm text-xs text-slate-600">
                  {ev.reason_category ? (
                    <span className="mr-1 font-mono text-[10px] font-semibold text-slate-700">
                      [{ev.reason_category}]
                    </span>
                  ) : null}
                  {ev.note || "—"}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </div>
  );
}
