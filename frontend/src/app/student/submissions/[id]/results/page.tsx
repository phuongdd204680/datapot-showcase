"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowLeft,
  ArrowRight,
  Cpu,
  FileEdit,
  RefreshCw,
} from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { useToast } from "@/context/toast-context";
import {
  fetchSubmissionDetail,
  getErrorMessage,
  maskSubmissionPrivacy,
} from "@/lib/api";
import type { SubmissionFullDetailResponse } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { PageHeader } from "@/components/shared/PageHeader";
import { RoleGuardCard } from "@/components/shared/RoleGuardCard";
import { StatusBadge } from "@/components/shared/StatusBadge";
import { PrivacySidebar } from "@/components/student/PrivacySidebar";
import { QualityScoreCard } from "@/components/student/QualityScoreCard";

export default function StudentSubmissionResultsPage(): React.JSX.Element {
  const params = useParams<{ id: string }>();
  const { personaKey, activePersona } = usePersona();
  const { pushToast } = useToast();

  const [data, setData] = useState<SubmissionFullDetailResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [masking, setMasking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (activePersona.role !== "STUDENT" || !params.id) return;
    setLoading(true);
    setError(null);
    try {
      const detail = await fetchSubmissionDetail(personaKey, params.id);
      setData(detail);
    } catch (err) {
      setError(getErrorMessage(err, "Unable to load AI simulation results."));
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

  const handleMaskAll = async () => {
    if (!params.id) return;
    setMasking(true);
    try {
      const res = await maskSubmissionPrivacy(personaKey, params.id, "ALL");
      pushToast({
        variant: "success",
        title: `Masked ${res.masked_count} sensitive finding(s)`,
        description: `Updated Quality Score: ${res.quality_evaluation.quality_score}/100`,
      });
      await load();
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
      await maskSubmissionPrivacy(personaKey, params.id, "SELECTED", [findingId]);
      pushToast({ variant: "success", title: "Sensitive span masked" });
      await load();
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

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-2">
        <Link
          href="/student"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          <span>Back to Student Dashboard</span>
        </Link>
        {data?.simulation_metadata ? (
          <Badge variant="purple">
            <Cpu className="h-3 w-3" aria-hidden="true" />
            <span>
              Simulated · {data.simulation_metadata.engine} v{data.simulation_metadata.version}
            </span>
          </Badge>
        ) : null}
      </div>

      <PageHeader
        title="AI Simulation Diagnostic Results"
        description="Review your generated title candidates, privacy detections, and quality rubric before editing and signing consent."
        badge={data ? <StatusBadge status={data.status} /> : null}
        actions={
          data ? (
            <>
              <Button variant="secondary" size="sm" asChild>
                <Link href={`/student/submissions/${data.submission_id}/processing`}>
                  <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>Re-Run Simulated AI</span>
                </Link>
              </Button>
              <Button asChild>
                <Link href={`/student/submissions/${data.submission_id}/edit`}>
                  <FileEdit className="h-4 w-4" aria-hidden="true" />
                  <span>Open Content Editor & Approve</span>
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Link>
              </Button>
            </>
          ) : null
        }
      />

      {loading ? (
        <div className="grid gap-6 lg:grid-cols-12">
          <Skeleton className="h-80 lg:col-span-7" />
          <Skeleton className="h-80 lg:col-span-5" />
        </div>
      ) : error || !data || !data.generated_content ? (
        <ErrorBanner
          message={
            error ??
            "No AI simulation output found yet. Run the Simulated AI pipeline first."
          }
          onRetry={() => void load()}
        />
      ) : (
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Left 7 cols: Title candidates + generated narrative preview */}
          <div className="space-y-5 lg:col-span-7">
            <Card className="border-violet-200 bg-violet-50/30">
              <CardHeader className="pb-3">
                <CardTitle>Title Suggestions (3 Angles)</CardTitle>
                <CardDescription>
                  Select or customize your final headline in the Content Editor.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <ol className="space-y-2 text-sm">
                  {data.generated_content.title_candidates.map((title, idx) => (
                    <li
                      key={idx}
                      className={`rounded-lg border px-3.5 py-2.5 ${
                        title === data.generated_content?.selected_title
                          ? "border-blue-300 bg-white font-semibold text-slate-900"
                          : "border-slate-200 bg-white/80 text-slate-700"
                      }`}
                    >
                      <span className="mr-2 font-mono text-xs text-violet-600">
                        0{idx + 1}.
                      </span>
                      {title}
                    </li>
                  ))}
                </ol>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Generated Case-Study Preview</CardTitle>
                <CardDescription>
                  Synthesized strictly from your raw notes without adding unstated metrics.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4 text-sm leading-relaxed text-slate-700">
                <div>
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Executive Summary
                  </h4>
                  <p className="mt-1">{data.generated_content.executive_summary}</p>
                </div>
                <div>
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Business Challenge
                  </h4>
                  <p className="mt-1">{data.generated_content.challenge_section}</p>
                </div>
                <div>
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Technical Solution
                  </h4>
                  <p className="mt-1">{data.generated_content.solution_section}</p>
                </div>
                <div>
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Key Insights & Impact
                  </h4>
                  <p className="mt-1">{data.generated_content.insights_section}</p>
                </div>
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3.5">
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Ready-to-Share Social Caption
                  </h4>
                  <p className="mt-1 text-slate-700">
                    {data.generated_content.social_caption}
                  </p>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Right 5 cols: Privacy Guardrails + Quality Score */}
          <div className="space-y-5 lg:col-span-5">
            {data.privacy_report ? (
              <PrivacySidebar
                report={data.privacy_report}
                masking={masking}
                readOnly={!["AI_GENERATED", "REVISION_REQUESTED"].includes(data.status)}
                onMaskAll={() => void handleMaskAll()}
                onMaskSingle={(id) => void handleMaskSingle(id)}
              />
            ) : null}

            {data.quality_evaluation ? (
              <QualityScoreCard
                evaluation={data.quality_evaluation}
                simulationMetadata={data.simulation_metadata}
              />
            ) : null}
          </div>
        </div>
      )}
    </div>
  );
}
