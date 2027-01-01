"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import { Eraser, Loader2, RotateCcw, ShieldCheck } from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { resolveAssetUrl } from "@/lib/api";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

interface RedactionBox {
  x: number;
  y: number;
  w: number;
  h: number;
}

interface ImageRedactionModalProps {
  open: boolean;
  imageUrl: string | null;
  caption?: string;
  onClose: () => void;
  onSaveFlattened: (blob: Blob) => Promise<void>;
}

export function ImageRedactionModal({
  open,
  imageUrl,
  caption,
  onClose,
  onSaveFlattened,
}: ImageRedactionModalProps): React.JSX.Element {
  const { personaKey } = usePersona();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const imageRef = useRef<HTMLImageElement | null>(null);
  const [boxes, setBoxes] = useState<RedactionBox[]>([]);
  const [draftBox, setDraftBox] = useState<RedactionBox | null>(null);
  const [isDrawing, setIsDrawing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [loadError, setLoadError] = useState<string | null>(null);
  const startPointRef = useRef<{ x: number; y: number } | null>(null);

  const redraw = useCallback(
    (activeBoxes: RedactionBox[], previewBox: RedactionBox | null) => {
      const canvas = canvasRef.current;
      const img = imageRef.current;
      if (!canvas || !img) return;
      const ctx = canvas.getContext("2d");
      if (!ctx) return;

      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(img, 0, 0, canvas.width, canvas.height);

      for (const box of activeBoxes) {
        ctx.fillStyle = "#0F172A";
        ctx.fillRect(box.x, box.y, box.w, box.h);
        ctx.strokeStyle = "#334155";
        ctx.lineWidth = 2;
        ctx.strokeRect(box.x, box.y, box.w, box.h);
      }

      if (previewBox) {
        ctx.fillStyle = "rgba(15, 23, 42, 0.72)";
        ctx.fillRect(previewBox.x, previewBox.y, previewBox.w, previewBox.h);
        ctx.strokeStyle = "#7C3AED";
        ctx.lineWidth = 2;
        ctx.strokeRect(previewBox.x, previewBox.y, previewBox.w, previewBox.h);
      }
    },
    []
  );

  useEffect(() => {
    if (!open || !imageUrl) return;
    setBoxes([]);
    setDraftBox(null);
    setLoadError(null);

    const img = new window.Image();
    img.crossOrigin = "anonymous";
    img.onload = () => {
      imageRef.current = img;
      const canvas = canvasRef.current;
      if (!canvas) return;
      canvas.width = img.naturalWidth || 1280;
      canvas.height = img.naturalHeight || 800;
      redraw([], null);
    };
    img.onerror = () => {
      setLoadError("Unable to load screenshot onto redaction canvas.");
    };
    img.src = resolveAssetUrl(imageUrl, personaKey);
  }, [open, imageUrl, personaKey, redraw]);

  useEffect(() => {
    redraw(boxes, draftBox);
  }, [boxes, draftBox, redraw]);

  const toCanvasCoords = (event: React.PointerEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return { x: 0, y: 0 };
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    return {
      x: (event.clientX - rect.left) * scaleX,
      y: (event.clientY - rect.top) * scaleY,
    };
  };

  const handlePointerDown = (event: React.PointerEvent<HTMLCanvasElement>) => {
    event.currentTarget.setPointerCapture(event.pointerId);
    const pt = toCanvasCoords(event);
    startPointRef.current = pt;
    setIsDrawing(true);
    setDraftBox({ x: pt.x, y: pt.y, w: 0, h: 0 });
  };

  const handlePointerMove = (event: React.PointerEvent<HTMLCanvasElement>) => {
    if (!isDrawing || !startPointRef.current) return;
    const pt = toCanvasCoords(event);
    const start = startPointRef.current;
    setDraftBox({
      x: Math.min(start.x, pt.x),
      y: Math.min(start.y, pt.y),
      w: Math.abs(pt.x - start.x),
      h: Math.abs(pt.y - start.y),
    });
  };

  const handlePointerUp = () => {
    if (!isDrawing) return;
    setIsDrawing(false);
    startPointRef.current = null;
    if (draftBox && draftBox.w >= 8 && draftBox.h >= 8) {
      setBoxes((prev) => [...prev, draftBox]);
    }
    setDraftBox(null);
  };

  const handleSave = async () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    setSaving(true);
    try {
      redraw(boxes, null);
      const blob = await new Promise<Blob | null>((resolve) =>
        canvas.toBlob((result) => resolve(result), "image/png")
      );
      if (!blob) {
        throw new Error("Failed to export flattened PNG image.");
      }
      await onSaveFlattened(blob);
      onClose();
    } catch {
      setLoadError("Could not export redacted screenshot. Please retry.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={(next) => !saving && !next && onClose()}>
      <DialogContent className="max-w-4xl">
        <DialogHeader>
          <DialogTitle>Mask / Redact Sensitive Regions</DialogTitle>
          <DialogDescription>
            Click and drag solid dark boxes over company logos, KPI figures, or customer names.
            Saving exports a permanently flattened PNG image ({caption || "Screenshot"}).
          </DialogDescription>
        </DialogHeader>

        {loadError ? (
          <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
            {loadError}
          </div>
        ) : null}

        <div className="overflow-hidden rounded-lg border border-slate-200 bg-slate-100">
          <canvas
            ref={canvasRef}
            onPointerDown={handlePointerDown}
            onPointerMove={handlePointerMove}
            onPointerUp={handlePointerUp}
            className="max-h-[55vh] w-full cursor-crosshair touch-none object-contain"
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
          <span>
            {boxes.length} redaction box{boxes.length === 1 ? "" : "es"} applied
          </span>
          <div className="flex items-center gap-2">
            <Button
              type="button"
              variant="secondary"
              size="sm"
              disabled={boxes.length === 0 || saving}
              onClick={() => setBoxes((prev) => prev.slice(0, -1))}
            >
              <Eraser className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Undo Last Box</span>
            </Button>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              disabled={boxes.length === 0 || saving}
              onClick={() => setBoxes([])}
            >
              <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Reset</span>
            </Button>
          </div>
        </div>

        <DialogFooter>
          <Button type="button" variant="secondary" disabled={saving} onClick={onClose}>
            Cancel (Keep Original)
          </Button>
          <Button
            type="button"
            variant="ai"
            disabled={saving || boxes.length === 0}
            onClick={() => void handleSave()}
          >
            {saving ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            ) : (
              <ShieldCheck className="h-4 w-4" aria-hidden="true" />
            )}
            <span>Save Flattened Redacted Image</span>
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
