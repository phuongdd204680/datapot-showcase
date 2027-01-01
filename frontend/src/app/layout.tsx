import type { Metadata } from "next";
import React from "react";

import { PersonaProvider } from "@/context/persona-context";
import { ToastProvider } from "@/context/toast-context";
import { GlobalNavbar } from "@/components/shared/GlobalNavbar";

import "./globals.css";

export const metadata: Metadata = {
  title: "Datapot Showcase — Góc sản phẩm học viên",
  description:
    "Nền tảng chia sẻ sản phẩm học tập Datapot an toàn dữ liệu với kiểm duyệt và sự đồng thuận của học viên.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>): React.JSX.Element {
  return (
    <html lang="vi">
      <body className="min-h-screen bg-slate-50 text-slate-900">
        <ToastProvider>
          <PersonaProvider>
            <div className="flex min-h-screen flex-col">
              <GlobalNavbar />
              <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 lg:px-8">
                {children}
              </main>
              <footer className="border-t border-slate-200 bg-white py-5">
                <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-2 px-4 text-xs text-slate-500 sm:flex-row sm:px-6 lg:px-8">
                  <span>Datapot Showcase · Góc sản phẩm học viên</span>
                  <span>Privacy-first, consent-gated student project showcase platform</span>
                </div>
              </footer>
            </div>
          </PersonaProvider>
        </ToastProvider>
      </body>
    </html>
  );
}
