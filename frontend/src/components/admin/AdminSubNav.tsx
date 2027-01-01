"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { BarChart3, ClipboardList, History } from "lucide-react";

import { cn } from "@/lib/utils";

const ADMIN_TABS = [
  { href: "/admin", label: "Overview & Analytics", icon: BarChart3, exact: true },
  { href: "/admin/queue", label: "Moderation Queue", icon: ClipboardList, exact: false },
  { href: "/admin/history", label: "Moderation History", icon: History, exact: false },
];

export function AdminSubNav(): React.JSX.Element {
  const pathname = usePathname();

  return (
    <div className="flex flex-wrap items-center gap-1.5 border-b border-slate-200 pb-3">
      {ADMIN_TABS.map((tab) => {
        const Icon = tab.icon;
        const active = tab.exact
          ? pathname === tab.href
          : pathname.startsWith(tab.href);
        return (
          <Link
            key={tab.href}
            href={tab.href}
            className={cn(
              "inline-flex items-center gap-2 rounded-lg px-3.5 py-2 text-sm font-medium transition-colors",
              active
                ? "bg-blue-600 text-white"
                : "border border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
            )}
          >
            <Icon className="h-4 w-4" aria-hidden="true" />
            <span>{tab.label}</span>
          </Link>
        );
      })}
    </div>
  );
}
