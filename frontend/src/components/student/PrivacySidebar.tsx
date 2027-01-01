"use client";

import React from "react";
import { AlertTriangle, CheckCircle2, Loader2, Shield, Sparkles } from "lucide-react";

import type { PrivacyFindingDTO, PrivacyReportDTO } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { PrivacyRiskBadge } from "@/components/shared/PrivacyRiskBadge";

interface PrivacySidebarProps {
  report: PrivacyReportDTO;
  masking?: boolean;
  readOnly?: boolean;
  onMaskAll?: () => void;
  onMaskSingle?: (findingId: string) => void;
}

const FIELD_LABELS: Record<string, string> = {
  selected_title: "Project Title",
  executive_summary: "Executive Summary",
  challenge_section: "Business Challenge",
  solution_section: "Technical Solution",
  insights_section: "Key Insights",
  social_caption: "Social Caption",
};

export function PrivacySidebar({
  report,
  masking = false,
  readOnly = false,
  onMaskAll,
  onMaskSingle,
}: PrivacySidebarProps): React.JSX.Element {
  const openFindings = report.findings.filter((f) => f.resolution_status === "OPEN");

  return (
    <Card className="border-slate-200">
      <CardHeader className="space-y-2 pb-3">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Shield className="h-4 w-4 text-blue-600" aria-hidden="true" />
            <CardTitle>Privacy Guardrails</CardTitle>
          </div>
          <PrivacyRiskBadge level={report.privacy_risk_level} />
        </div>
        <CardDescription>
          {report.open_critical_count > 0
            ? `${report.open_critical_count} CRITICAL alert(s) must be masked or removed before signing consent.`
            : report.open_warning_count > 0
              ? `${report.open_warning_count} WARNING alert(s) detected. Review before submitting.`
              : "No open sensitive data alerts detected."}
        </CardDescription>
      </CardHeader>

      <CardContent className="space-y-3">
        {!readOnly && openFindings.length > 0 && onMaskAll ? (
          <Button
            type="button"
            variant="ai"
            className="w-full"
            disabled={masking}
            onClick={onMaskAll}
          >
            {masking ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            ) : (
              <Sparkles className="h-4 w-4" aria-hidden="true" />
            )}
            <span>Mask All Sensitive Data ({openFindings.length})</span>
          </Button>
        ) : null}

        {openFindings.length === 0 ? (
          <div className="flex items-start gap-2.5 rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-800">
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" aria-hidden="true" />
            <span>
              0 Open Privacy Alerts — Text is cleared for Student Publishing Consent.
            </span>
          </div>
        ) : (
          <ul className="space-y-2">
            {openFindings.map((finding: PrivacyFindingDTO) => {
              const isCritical = finding.severity === "CRITICAL";
              return (
                <li
                  key={finding.id}
                  className={`rounded-lg border p-3 text-xs ${
                    isCritical
                      ? "border-red-200 bg-red-50/70 text-red-900"
                      : "border-amber-200 bg-amber-50/70 text-amber-900"
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <AlertTriangle
                        className={`h-3.5 w-3.5 ${
                          isCritical ? "text-red-600" : "text-amber-600"
                        }`}
                        aria-hidden="true"
                      />
                      <Badge variant={isCritical ? "red" : "amber"}>
                        {finding.severity}
                      </Badge>
                      <span className="font-mono text-[11px] font-semibold">
                        {finding.rule_code}
                      </span>
                    </div>
                    {!readOnly && onMaskSingle ? (
                      <Button
                        type="button"
                        variant="secondary"
                        size="sm"
                        className="h-7 px-2 text-[11px]"
                        disabled={masking}
                        onClick={() => onMaskSingle(finding.id)}
                      >
                        Mask
                      </Button>
                    ) : null}
                  </div>
                  <p className="mt-1.5 text-[11px] text-slate-600">
                    In <strong>{FIELD_LABELS[finding.field_name] ?? finding.field_name}</strong>:
                  </p>
                  <p className="mt-1 rounded bg-white/80 px-2 py-1 font-mono text-[11px] text-slate-900">
                    {finding.matched_excerpt}
                  </p>
                  <p className="mt-1 text-[11px] text-slate-600">
                    Replacement:{" "}
                    <span className="font-medium text-slate-800">
                      {finding.replacement_token}
                    </span>
                  </p>
                </li>
              );
            })}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
