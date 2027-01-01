"use client";

import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";
import { usePathname, useRouter } from "next/navigation";

import type { DemoPersonaKey, DemoPersonaOption, UserRole } from "@/lib/types";

const STORAGE_KEY = "datapot_demo_persona";

export const DEMO_PERSONAS: readonly DemoPersonaOption[] = [
  {
    key: "public-visitor",
    role: "PUBLIC",
    displayName: "Public Visitor",
    shortLabel: "Public Visitor (Unauthenticated)",
    subtitle: "Browse Public Showcase read-only",
    homePath: "/",
  },
  {
    key: "student-open-01",
    role: "STUDENT",
    displayName: "Nguyễn Minh Anh",
    shortLabel: "Student: Nguyễn Minh Anh (Open Class)",
    subtitle: "Open Cohort · PBI-K42",
    cohortType: "OPEN",
    homePath: "/student",
  },
  {
    key: "student-corp-01",
    role: "STUDENT",
    displayName: "Trần Hoàng Nam",
    shortLabel: "Student: Trần Hoàng Nam (Corporate B2B)",
    subtitle: "Corporate Cohort · FAB-DN-08",
    cohortType: "CORPORATE",
    homePath: "/student",
  },
  {
    key: "admin-mod-01",
    role: "ADMIN",
    displayName: "Lê Thu Hà",
    shortLabel: "Admin: Lê Thu Hà (Moderator)",
    subtitle: "Datapot Product & Academic Moderator",
    homePath: "/admin",
  },
] as const;

function resolveDefaultPersona(): DemoPersonaKey {
  const envDefault = process.env.NEXT_PUBLIC_DEFAULT_PERSONA;
  const matched = DEMO_PERSONAS.find((p) => p.key === envDefault);
  return matched ? matched.key : "public-visitor";
}

function isRouteAllowedForRole(pathname: string, role: UserRole): boolean {
  if (pathname.startsWith("/admin")) {
    return role === "ADMIN";
  }
  if (pathname.startsWith("/student")) {
    return role === "STUDENT";
  }
  return true;
}

interface PersonaContextValue {
  personaKey: DemoPersonaKey;
  activePersona: DemoPersonaOption;
  personas: readonly DemoPersonaOption[];
  toastMessage: string | null;
  setPersona: (key: DemoPersonaKey, options?: { redirect?: boolean }) => void;
  dismissToast: () => void;
}

const PersonaContext = createContext<PersonaContextValue | null>(null);

export function PersonaProvider({
  children,
}: {
  children: React.ReactNode;
}): React.JSX.Element {
  const router = useRouter();
  const pathname = usePathname();
  const [personaKey, setPersonaKey] = useState<DemoPersonaKey>(resolveDefaultPersona);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  useEffect(() => {
    try {
      const saved = window.localStorage.getItem(STORAGE_KEY);
      if (saved && DEMO_PERSONAS.some((p) => p.key === saved)) {
        setPersonaKey(saved as DemoPersonaKey);
      }
    } catch {
      // Ignore storage access errors in restricted contexts
    }
  }, []);

  useEffect(() => {
    if (!toastMessage) return;
    const timer = window.setTimeout(() => setToastMessage(null), 3200);
    return () => window.clearTimeout(timer);
  }, [toastMessage]);

  const setPersona = useCallback(
    (nextKey: DemoPersonaKey, options?: { redirect?: boolean }) => {
      const target =
        DEMO_PERSONAS.find((p) => p.key === nextKey) ?? DEMO_PERSONAS[0];
      setPersonaKey(target.key);
      try {
        window.localStorage.setItem(STORAGE_KEY, target.key);
      } catch {
        // Ignore storage access errors
      }
      setToastMessage(`Switched to ${target.shortLabel}`);

      const shouldRedirect = options?.redirect ?? true;
      if (shouldRedirect && !isRouteAllowedForRole(pathname, target.role)) {
        router.push(target.homePath);
      }
    },
    [pathname, router]
  );

  const dismissToast = useCallback(() => setToastMessage(null), []);

  const activePersona = useMemo(
    () =>
      DEMO_PERSONAS.find((p) => p.key === personaKey) ?? DEMO_PERSONAS[0],
    [personaKey]
  );

  const value = useMemo<PersonaContextValue>(
    () => ({
      personaKey,
      activePersona,
      personas: DEMO_PERSONAS,
      toastMessage,
      setPersona,
      dismissToast,
    }),
    [personaKey, activePersona, toastMessage, setPersona, dismissToast]
  );

  return (
    <PersonaContext.Provider value={value}>{children}</PersonaContext.Provider>
  );
}

export function usePersona(): PersonaContextValue {
  const ctx = useContext(PersonaContext);
  if (!ctx) {
    throw new Error("usePersona must be used inside a PersonaProvider");
  }
  return ctx;
}
