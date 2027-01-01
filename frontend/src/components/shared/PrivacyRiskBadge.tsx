import React from "react";
import { AlertTriangle, ShieldAlert, ShieldCheck } from "lucide-react";

import type { PrivacyRiskLevel } from "@/lib/types";
import { PRIVACY_RISK_LABELS } from "@/lib/formatters";
import { Badge, type BadgeProps } from "@/components/ui/badge";

const RISK_VARIANTS: Record<PrivacyRiskLevel, BadgeProps["variant"]> = {
  LOW: "emerald",
  MEDIUM: "amber",
  HIGH: "red",
};

export function PrivacyRiskBadge({
  level,
  className,
}: {
  level: PrivacyRiskLevel;
  className?: string;
}): React.JSX.Element {
  const Icon =
    level === "LOW"
      ? ShieldCheck
      : level === "MEDIUM"
        ? ShieldAlert
        : AlertTriangle;

  return (
    <Badge variant={RISK_VARIANTS[level]} className={className}>
      <Icon className="h-3.5 w-3.5" aria-hidden="true" />
      <span>{PRIVACY_RISK_LABELS[level]}</span>
    </Badge>
  );
}
