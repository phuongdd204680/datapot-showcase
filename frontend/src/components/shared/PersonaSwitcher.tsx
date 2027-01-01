"use client";

import React from "react";
import { UserCog } from "lucide-react";

import { usePersona } from "@/context/persona-context";
import type { DemoPersonaKey } from "@/lib/types";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

export function PersonaSwitcher(): React.JSX.Element {
  const { personaKey, personas, setPersona } = usePersona();

  return (
    <div className="flex min-w-0 items-center gap-2 rounded-lg border border-violet-200 bg-violet-50/60 px-2 py-1 sm:px-2.5">
      <div className="hidden items-center gap-1.5 text-xs font-medium text-violet-700 sm:flex">
        <UserCog className="h-3.5 w-3.5" aria-hidden="true" />
        <span>Demo Persona:</span>
      </div>
      <Select
        value={personaKey}
        onValueChange={(value) => setPersona(value as DemoPersonaKey)}
      >
        <SelectTrigger
          aria-label="Select demo persona"
          className="h-8 w-[155px] max-w-[46vw] border-violet-200 bg-white text-xs font-medium text-slate-800 sm:w-[270px] sm:max-w-none"
        >
          <SelectValue placeholder="Choose demo persona" />
        </SelectTrigger>
        <SelectContent align="end">
          {personas.map((persona) => (
            <SelectItem key={persona.key} value={persona.key}>
              {persona.shortLabel}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
