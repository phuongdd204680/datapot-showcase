"use client";

import React from "react";

import { usePersona } from "@/context/persona-context";
import { resolveAssetUrl } from "@/lib/api";
import type { ScreenshotDTO } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { SafeImage } from "@/components/shared/SafeImage";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

interface ScreenshotLightboxProps {
  screenshot: ScreenshotDTO | null;
  onClose: () => void;
}

export function ScreenshotLightbox({
  screenshot,
  onClose,
}: ScreenshotLightboxProps): React.JSX.Element {
  const { personaKey } = usePersona();
  return (
    <Dialog open={screenshot !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="max-w-5xl">
        <DialogHeader>
          <div className="flex flex-wrap items-center gap-2 pr-6">
            <DialogTitle>{screenshot?.caption || "Sanitized Screenshot Preview"}</DialogTitle>
            {screenshot?.is_redacted ? (
              <Badge variant="emerald">Redacted / Masked</Badge>
            ) : null}
          </div>
          <DialogDescription>
            Static raster snapshot ({screenshot?.filename})
          </DialogDescription>
        </DialogHeader>
        {screenshot ? (
          <div className="min-h-[240px] overflow-hidden rounded-lg border border-slate-200 bg-slate-100">
            <SafeImage
              src={resolveAssetUrl(screenshot.url, personaKey)}
              alt={screenshot.caption || "Project screenshot"}
              className="max-h-[72vh] w-full object-contain"
              fallbackLabel="Screenshot image unavailable"
            />
          </div>
        ) : null}
      </DialogContent>
    </Dialog>
  );
}
