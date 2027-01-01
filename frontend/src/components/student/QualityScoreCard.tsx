"use client";

import React from "react";
import { Award, CheckCircle2, Lightbulb, RefreshCw } from "lucide-react";

import type { QualityEvaluationDTO, SimulationMetadataDTO } from "@/lib/types";
import { formatQualityBand } from "@/lib/formatters";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

interface QualityScoreCardProps {
  evaluation: QualityEvaluationDTO;
  simulationMetadata?: SimulationMetadataDTO | null;
  scanning?: boolean;
  onRescan?: () => void;
}

const FALLBACK_LABELS: Record<string, { label: string; max: number }> = {
  problem_clarity: { label: "Problem & Objective Clarity", max: 20 },
  technical_specificity: { label: "Technical Specificity", max: 25 },
  insights_depth: { label: "Business Value & Insights", max: 20 },
  visual_completeness: { label: "Visuals & Readability", max: 20 },
  privacy_readiness: { label: "Privacy Readiness", max: 15 },
};

export function QualityScoreCard({
  evaluation,
  simulationMetadata,
  scanning = false,
  onRescan,
}: QualityScoreCardProps): React.JSX.Element {
  const score = evaluation.quality_score;
  const bandVariant =
    score >= 80 ? "emeraldSolid" : score >= 60 ? "blue" : "amber";

  const criteriaList =
    evaluation.criteria_details.length > 0
      ? evaluation.criteria_details
      : Object.entries(evaluation.quality_breakdown).map(([key, val]) => ({
          key,
          label: FALLBACK_LABELS[key]?.label ?? key,
          score: val,
          max_score: FALLBACK_LABELS[key]?.max ?? 20,
          explanation: "",
        }));

  return (
    <Card>
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between gap-2">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <Award className="h-4 w-4 text-violet-600" aria-hidden="true" />
              <CardTitle>Content Quality Score</CardTitle>
            </div>
            <CardDescription>
              Explainable 0–100 rubric across 5 showcase criteria.
            </CardDescription>
          </div>
          {onRescan ? (
            <Button
              type="button"
              variant="secondary"
              size="sm"
              disabled={scanning}
              onClick={onRescan}
            >
              <RefreshCw
                className={`h-3.5 w-3.5 ${scanning ? "animate-spin" : ""}`}
                aria-hidden="true"
              />
              <span>Re-Score</span>
            </Button>
          ) : null}
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        <div className="flex items-center justify-between rounded-lg border border-slate-200 bg-slate-50 p-3.5">
          <div>
            <p className="text-xs font-medium text-slate-500">Overall Score</p>
            <div className="mt-0.5 flex items-baseline gap-1.5">
              <span className="font-mono text-3xl font-bold text-slate-900">
                {score}
              </span>
              <span className="font-mono text-xs text-slate-500">/ 100</span>
            </div>
          </div>
          <div className="flex flex-col items-end gap-1.5">
            <Badge variant={bandVariant}>{formatQualityBand(score)}</Badge>
            {simulationMetadata ? (
              <span className="font-mono text-[11px] text-violet-700">
                {simulationMetadata.engine} v{simulationMetadata.version} (simulated)
              </span>
            ) : null}
          </div>
        </div>

        <div className="space-y-2.5">
          {criteriaList.map((criterion) => {
            const pct = Math.min(
              100,
              Math.round((criterion.score / Math.max(1, criterion.max_score)) * 100)
            );
            return (
              <div key={criterion.key} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-medium text-slate-700">{criterion.label}</span>
                  <span className="font-mono text-slate-600">
                    {criterion.score}/{criterion.max_score}
                  </span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
                  <div
                    className={`h-full rounded-full transition-all ${
                      pct >= 80
                        ? "bg-emerald-500"
                        : pct >= 55
                          ? "bg-blue-600"
                          : "bg-amber-500"
                    }`}
                    style={{ width: `${pct}%` }}
                  />
                </div>
                {criterion.explanation ? (
                  <p className="text-[11px] text-slate-500">{criterion.explanation}</p>
                ) : null}
              </div>
            );
          })}
        </div>

        <div className="space-y-2 border-t border-slate-200 pt-3">
          <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-800">
            <Lightbulb className="h-3.5 w-3.5 text-violet-600" aria-hidden="true" />
            <span>Improvement Suggestions</span>
          </div>
          {evaluation.improvement_recommendations.length === 0 ? (
            <div className="flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 p-2.5 text-xs text-emerald-800">
              <CheckCircle2 className="h-4 w-4 text-emerald-600" aria-hidden="true" />
              <span>Nội dung đạt chuẩn Showcase Ready!</span>
            </div>
          ) : (
            <ul className="space-y-1.5 text-xs text-slate-600">
              {evaluation.improvement_recommendations.map((tip, idx) => (
                <li
                  key={idx}
                  className="rounded-md border border-slate-200 bg-slate-50 px-2.5 py-2"
                >
                  {tip}
                </li>
              ))}
            </ul>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
