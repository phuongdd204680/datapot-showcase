"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import {
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  Circle,
  Cpu,
  Loader2,
  RefreshCw,
} from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { getErrorMessage, simulateSubmissionAI } from "@/lib/api";
import type { SimulationMetadataDTO } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { RoleGuardCard } from "@/components/shared/RoleGuardCard";

const PIPELINE_STEPS = [
  "Synthesizing 4-part case study & social caption from guided notes",
  "Generating 3 multi-angle showcase title candidates",
  "Scanning PII, credentials & corporate confidentiality patterns",
  "Calculating 0–100 explainable quality score & coaching suggestions",
];

export default function StudentSubmissionProcessingPage(): React.JSX.Element {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const { personaKey, activePersona } = usePersona();

  const [completedSteps, setCompletedSteps] = useState(0);
  const [done, setDone] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [meta, setMeta] = useState<SimulationMetadataDTO | null>(null);
  const startedRef = useRef(false);

  const runSimulation = useCallback(async () => {
    if (activePersona.role !== "STUDENT" || !params.id) return;
    setError(null);
    setDone(false);
    setCompletedSteps(1);

    try {
      const response = await simulateSubmissionAI(personaKey, params.id, "FULL");
      setMeta(response.simulation_metadata);
      setCompletedSteps(2);
      await new Promise((r) => window.setTimeout(r, 150));
      setCompletedSteps(3);
      await new Promise((r) => window.setTimeout(r, 150));
      setCompletedSteps(4);
      setDone(true);
    } catch (err) {
      setError(getErrorMessage(err, "Simulated AI processing failed."));
    }
  }, [activePersona.role, params.id, personaKey]);

  useEffect(() => {
    if (activePersona.role !== "STUDENT" || startedRef.current) return;
    startedRef.current = true;
    void runSimulation();
  }, [activePersona.role, runSimulation]);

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

  return (
    <div className="mx-auto max-w-xl py-10">
      <Card>
        <CardHeader className="space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Cpu className="h-5 w-5 text-violet-600" aria-hidden="true" />
              <CardTitle>Simulated AI Engine — Preparing Draft</CardTitle>
            </div>
            <Badge variant="purple">
              {meta
                ? `${meta.engine} v${meta.version}`
                : "Offline Rule-Based Engine"}
            </Badge>
          </div>
          <CardDescription>
            Running deterministic local Python pipeline with zero external LLM calls.
          </CardDescription>
        </CardHeader>

        <CardContent className="space-y-5">
          <ul className="space-y-3">
            {PIPELINE_STEPS.map((step, index) => {
              const stepNum = index + 1;
              const isCompleted = completedSteps >= stepNum && (done || stepNum < completedSteps);
              const isRunning = !done && !error && completedSteps === stepNum;
              const isFailed = Boolean(error) && completedSteps === stepNum;

              return (
                <li
                  key={step}
                  className="flex items-center gap-3 rounded-lg border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 text-sm"
                >
                  {isFailed ? (
                    <AlertCircle className="h-4 w-4 shrink-0 text-red-600" aria-hidden="true" />
                  ) : isCompleted || done ? (
                    <CheckCircle2
                      className="h-4 w-4 shrink-0 text-emerald-600"
                      aria-hidden="true"
                    />
                  ) : isRunning ? (
                    <Loader2
                      className="h-4 w-4 shrink-0 animate-spin text-blue-600"
                      aria-hidden="true"
                    />
                  ) : (
                    <Circle className="h-4 w-4 shrink-0 text-slate-300" aria-hidden="true" />
                  )}
                  <span
                    className={
                      isCompleted || done ? "font-medium text-slate-900" : "text-slate-600"
                    }
                  >
                    {step}
                  </span>
                </li>
              );
            })}
          </ul>

          {error ? (
            <div className="space-y-3 rounded-lg border border-red-200 bg-red-50 p-3.5 text-xs text-red-800">
              <p className="font-semibold">Simulation could not complete</p>
              <p>{error}</p>
              <div className="flex flex-wrap gap-2 pt-1">
                <Button type="button" size="sm" onClick={() => void runSimulation()}>
                  <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>Retry Simulation</span>
                </Button>
                <Button variant="secondary" size="sm" asChild>
                  <Link href={`/student/submissions/${params.id}/intake`}>
                    Return to Submission Form
                  </Link>
                </Button>
              </div>
            </div>
          ) : null}

          {done ? (
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 pt-4">
              <Button variant="ghost" size="sm" asChild>
                <Link href="/student">Dashboard</Link>
              </Button>
              <div className="flex flex-wrap gap-2">
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() =>
                    router.push(`/student/submissions/${params.id}/edit`)
                  }
                >
                  Open Editor Directly
                </Button>
                <Button
                  type="button"
                  onClick={() =>
                    router.push(`/student/submissions/${params.id}/results`)
                  }
                >
                  <span>View AI Simulation Results</span>
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Button>
              </div>
            </div>
          ) : null}
        </CardContent>
      </Card>
    </div>
  );
}
