"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { X } from "lucide-react";

import { usePersona } from "@/context/persona-context";
import { cn } from "@/lib/utils";
import { PersonaSwitcher } from "@/components/shared/PersonaSwitcher";

interface NavLinkItem {
  href: string;
  label: string;
  isActive: (pathname: string) => boolean;
}

const NAV_ITEMS: NavLinkItem[] = [
  {
    href: "/",
    label: "Public Showcase",
    isActive: (p) => p === "/" || p.startsWith("/showcase"),
  },
  {
    href: "/student",
    label: "Student Portal",
    isActive: (p) => p.startsWith("/student"),
  },
  {
    href: "/admin",
    label: "Admin Moderation",
    isActive: (p) => p.startsWith("/admin"),
  },
];

export function GlobalNavbar(): React.JSX.Element {
  const pathname = usePathname();
  const { activePersona, toastMessage, dismissToast } = usePersona();

  return (
    <>
      <header className="sticky top-0 z-40 h-16 border-b border-slate-200 bg-white">
        <div className="mx-auto flex h-full max-w-7xl items-center justify-between gap-2 px-3 sm:gap-4 sm:px-6 lg:px-8">
          <div className="flex min-w-0 items-center gap-4 sm:gap-6">
            <Link
              href="/"
              className="flex shrink-0 items-center gap-1.5 rounded-md focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2 sm:gap-2"
            >
              <span className="text-base font-bold tracking-tight text-slate-900 sm:text-lg">
                Datapot
              </span>
              <span className="rounded-full border border-violet-200 bg-violet-50 px-2 py-0.5 text-[11px] font-semibold text-violet-700 sm:text-xs">
                Showcase
              </span>
            </Link>

            <nav aria-label="Primary workspaces" className="hidden items-center gap-1 md:flex">
              {NAV_ITEMS.map((item) => {
                const active = item.isActive(pathname);
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={cn(
                      "rounded-md px-3 py-2 text-sm font-medium transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600",
                      active
                        ? "bg-blue-50 text-blue-600"
                        : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                    )}
                  >
                    {item.label}
                  </Link>
                );
              })}
            </nav>
          </div>

          <div className="flex items-center gap-3">
            <span className="hidden text-xs text-slate-500 xl:inline">
              Role:{" "}
              <strong className="font-semibold text-slate-700">
                {activePersona.role}
              </strong>
            </span>
            <PersonaSwitcher />
          </div>
        </div>
      </header>

      {/* Mobile workspace bar */}
      <nav
        aria-label="Mobile workspaces"
        className="flex items-center gap-1 overflow-x-auto border-b border-slate-200 bg-white px-4 py-2 md:hidden"
      >
        {NAV_ITEMS.map((item) => {
          const active = item.isActive(pathname);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "whitespace-nowrap rounded-md px-3 py-1.5 text-xs font-medium transition-colors",
                active
                  ? "bg-blue-50 text-blue-600"
                  : "text-slate-600 hover:bg-slate-100"
              )}
            >
              {item.label}
            </Link>
          );
        })}
      </nav>

      {/* Non-intrusive persona toast notification */}
      {toastMessage ? (
        <div
          role="status"
          aria-live="polite"
          className="fixed bottom-4 right-4 z-50 flex items-center gap-3 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm text-slate-800 shadow-lg"
        >
          <span className="h-2 w-2 rounded-full bg-violet-600" aria-hidden="true" />
          <span>{toastMessage}</span>
          <button
            type="button"
            onClick={dismissToast}
            aria-label="Dismiss notification"
            className="rounded p-0.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        </div>
      ) : null}
    </>
  );
}
