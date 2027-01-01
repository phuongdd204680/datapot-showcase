"use client";

import React, { useEffect, useState } from "react";
import { ImageOff } from "lucide-react";

interface SafeImageProps {
  src: string;
  alt: string;
  className?: string;
  fallbackLabel?: string;
}

export function SafeImage({
  src,
  alt,
  className = "h-full w-full object-cover",
  fallbackLabel = "Screenshot unavailable",
}: SafeImageProps): React.JSX.Element {
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    setFailed(false);
  }, [src]);

  if (!src || failed) {
    return (
      <div
        role="img"
        aria-label={alt || fallbackLabel}
        className="flex h-full w-full flex-col items-center justify-center gap-1.5 bg-slate-100 p-4 text-center text-slate-400"
      >
        <ImageOff className="h-5 w-5" aria-hidden="true" />
        <span className="text-xs font-medium text-slate-500">{fallbackLabel}</span>
      </div>
    );
  }

  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={src}
      alt={alt}
      className={className}
      onError={() => setFailed(true)}
    />
  );
}
