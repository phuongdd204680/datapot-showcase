"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";

import { usePersona } from "@/context/persona-context";
import { fetchSubmissionDetail, getErrorMessage } from "@/lib/api";
import type { SubmissionFullDetailResponse } from "@/lib/types";
import { Skeleton } from "@/components/ui/skeleton";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { PageHeader } from "@/components/shared/PageHeader";
import { RoleGuardCard } from "@/components/shared/RoleGuardCard";
import { ProjectIntakeForm } from "@/components/student/ProjectIntakeForm";

export default function StudentSubmissionIntakePage(): React.JSX.Element {
  const params = useParams<{ id: string }>();
  const { personaKey, activePersona } = usePersona();
  const [data, setData] = useState<SubmissionFullDetailResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (activePersona.role !== "STUDENT" || !params.id) return;
    setLoading(true);
    setError(null);
    try {
      const res = await fetchSubmissionDetail(personaKey, params.id);
      setData(res);
    } catch (err) {
      setError(getErrorMessage(err, "Unable to load draft submission."));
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

  return (
    <div className="space-y-6">
      <PageHeader
        title="Continue Draft Submission"
        description="Update your raw project notes, screenshots, or redactions before running Simulated AI."
      />
      {loading ? (
        <div className="mx-auto max-w-4xl space-y-4">
          <Skeleton className="h-44 w-full" />
          <Skeleton className="h-64 w-full" />
        </div>
      ) : error || !data ? (
        <ErrorBanner
          message={error ?? "Draft submission not found."}
          onRetry={() => void load()}
        />
      ) : (
        <ProjectIntakeForm existingSubmission={data} />
      )}
    </div>
  );
}
