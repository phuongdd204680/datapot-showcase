import React from "react";

import type { SubmissionStatus } from "@/lib/types";
import { SUBMISSION_STATUS_LABELS } from "@/lib/formatters";
import { Badge, type BadgeProps } from "@/components/ui/badge";

const STATUS_VARIANTS: Record<SubmissionStatus, BadgeProps["variant"]> = {
  DRAFT: "neutral",
  AI_GENERATED: "purple",
  PENDING_REVIEW: "blue",
  REVISION_REQUESTED: "amber",
  APPROVED: "emerald",
  PUBLISHED: "emeraldSolid",
  REJECTED: "red",
  UNPUBLISHED: "neutral",
};

export function StatusBadge({
  status,
  className,
}: {
  status: SubmissionStatus;
  className?: string;
}): React.JSX.Element {
  return (
    <Badge variant={STATUS_VARIANTS[status]} className={className}>
      {SUBMISSION_STATUS_LABELS[status]}
    </Badge>
  );
}
