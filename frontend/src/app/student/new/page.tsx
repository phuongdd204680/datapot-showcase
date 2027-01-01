"use client";

import React from "react";

import { usePersona } from "@/context/persona-context";
import { PageHeader } from "@/components/shared/PageHeader";
import { RoleGuardCard } from "@/components/shared/RoleGuardCard";
import { ProjectIntakeForm } from "@/components/student/ProjectIntakeForm";

export default function NewProjectSubmissionPage(): React.JSX.Element {
  const { activePersona } = usePersona();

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
        title="New Project Submission"
        description="Share your Datapot analytics or AI project with structured prompts, static screenshots, and automatic privacy checks."
      />
      <ProjectIntakeForm />
    </div>
  );
}
