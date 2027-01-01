"use client";

import React from "react";
import Link from "next/link";
import { ShieldAlert } from "lucide-react";

import { usePersona } from "@/context/persona-context";
import type { DemoPersonaKey, UserRole } from "@/lib/types";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

interface RoleGuardCardProps {
  requiredRole: UserRole;
  recommendedPersonaKey: DemoPersonaKey;
  recommendedPersonaLabel: string;
  workspaceName: string;
}

export function RoleGuardCard({
  requiredRole,
  recommendedPersonaKey,
  recommendedPersonaLabel,
  workspaceName,
}: RoleGuardCardProps): React.JSX.Element {
  const { activePersona, setPersona } = usePersona();

  return (
    <div className="mx-auto max-w-2xl py-12">
      <Card>
        <CardHeader>
          <div className="mb-2 flex h-10 w-10 items-center justify-center rounded-lg border border-amber-200 bg-amber-50 text-amber-700">
            <ShieldAlert className="h-5 w-5" aria-hidden="true" />
          </div>
          <CardTitle>{workspaceName} requires {requiredRole} access</CardTitle>
          <CardDescription>
            You are currently viewing as{" "}
            <strong className="text-slate-700">{activePersona.shortLabel}</strong>.
            Switch your Demo Persona to explore this workspace or return to the Public Showcase.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap items-center gap-3">
          <Button
            type="button"
            onClick={() => setPersona(recommendedPersonaKey, { redirect: false })}
          >
            Switch to {recommendedPersonaLabel}
          </Button>
          <Button variant="secondary" asChild>
            <Link href="/">Return to Public Showcase</Link>
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
