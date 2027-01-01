"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowLeft,
  Award,
  Check,
  Copy,
  FileQuestion,
  ShieldCheck,
  Star,
  ZoomIn,
} from "lucide-react";

import { useToast } from "@/context/toast-context";
import {
  ApiClientError,
  fetchGalleryProjectDetail,
  fetchGalleryProjects,
  getErrorMessage,
  resolveAssetUrl,
} from "@/lib/api";
import { getCoursePillClass } from "@/lib/constants";
import { COURSE_LABELS, formatIsoDate } from "@/lib/formatters";
import type {
  PublicProjectCardDTO,
  PublicProjectDetailDTO,
  ScreenshotDTO,
} from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { SafeImage } from "@/components/shared/SafeImage";
import { ScreenshotLightbox } from "@/components/shared/ScreenshotLightbox";
import { ProjectGalleryCard } from "@/components/showcase/ProjectGalleryCard";

export default function PublicProjectDetailPage(): React.JSX.Element {
  const params = useParams<{ slug: string }>();
  const { pushToast } = useToast();

  const [project, setProject] = useState<PublicProjectDetailDTO | null>(null);
  const [related, setRelated] = useState<PublicProjectCardDTO[]>([]);
  const [activeShotIndex, setActiveShotIndex] = useState(0);
  const [lightboxImage, setLightboxImage] = useState<ScreenshotDTO | null>(null);
  const [loading, setLoading] = useState(true);
  const [notFound, setNotFound] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copiedKey, setCopiedKey] = useState<"link" | "social" | null>(null);

  const load = useCallback(async () => {
    if (!params.slug) return;
    setLoading(true);
    setNotFound(false);
    setError(null);
    try {
      const detail = await fetchGalleryProjectDetail(params.slug);
      setProject(detail);
      setActiveShotIndex(0);

      const relRes = await fetchGalleryProjects({
        course_code: detail.course_code,
        page_size: 4,
      });
      setRelated(
        relRes.items.filter((item) => item.public_slug !== detail.public_slug).slice(0, 3)
      );
    } catch (err) {
      if (err instanceof ApiClientError && err.status === 404) {
        setNotFound(true);
      } else {
        setError(getErrorMessage(err, "Unable to load showcase project."));
      }
    } finally {
      setLoading(false);
    }
  }, [params.slug]);

  useEffect(() => {
    void load();
  }, [load]);

  const handleCopy = async (text: string, key: "link" | "social", label: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedKey(key);
      pushToast({ variant: "success", title: `${label} copied to clipboard` });
      window.setTimeout(() => setCopiedKey(null), 2200);
    } catch {
      pushToast({ variant: "error", title: "Could not copy to clipboard" });
    }
  };

  if (loading) {
    return (
      <div className="mx-auto max-w-6xl space-y-6">
        <Skeleton className="h-10 w-64" />
        <div className="grid gap-6 lg:grid-cols-12">
          <Skeleton className="h-[460px] lg:col-span-8" />
          <Skeleton className="h-[360px] lg:col-span-4" />
        </div>
      </div>
    );
  }

  if (notFound) {
    return (
      <div className="mx-auto max-w-xl py-16">
        <Card>
          <CardHeader className="items-center text-center">
            <div className="mb-2 flex h-11 w-11 items-center justify-center rounded-lg border border-slate-200 bg-slate-100 text-slate-600">
              <FileQuestion className="h-5 w-5" aria-hidden="true" />
            </div>
            <CardTitle className="text-xl">Project Not Available</CardTitle>
            <CardDescription>
              Dự án này không tồn tại hoặc hiện không được công khai trên Góc sản phẩm học viên.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex justify-center">
            <Button asChild>
              <Link href="/">Explore Published Projects</Link>
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (error || !project) {
    return (
      <div className="mx-auto max-w-4xl">
        <ErrorBanner
          message={error ?? "Unable to load project."}
          onRetry={() => void load()}
        />
      </div>
    );
  }

  const activeShot = project.screenshots[activeShotIndex] ?? null;

  return (
    <div className="mx-auto max-w-6xl space-y-8">
      {/* Top Breadcrumb & Share Actions */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link
          href="/"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          <span>Quay lại Góc sản phẩm học viên</span>
        </Link>
        <div className="flex flex-wrap gap-2">
          <Button
            type="button"
            size="sm"
            onClick={() =>
              void handleCopy(window.location.href, "link", "Project link")
            }
          >
            {copiedKey === "link" ? (
              <Check className="h-3.5 w-3.5" aria-hidden="true" />
            ) : (
              <Copy className="h-3.5 w-3.5" aria-hidden="true" />
            )}
            <span>{copiedKey === "link" ? "Copied Link" : "Copy Project Link"}</span>
          </Button>
          <Button
            type="button"
            variant="secondary"
            size="sm"
            onClick={() =>
              void handleCopy(project.social_caption, "social", "Social post caption")
            }
          >
            {copiedKey === "social" ? (
              <Check className="h-3.5 w-3.5" aria-hidden="true" />
            ) : (
              <Copy className="h-3.5 w-3.5" aria-hidden="true" />
            )}
            <span>Copy Ready-to-Share Social Post</span>
          </Button>
        </div>
      </div>

      {/* Project Header */}
      <header className="space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          <Link
            href={`/?course=${project.course_code}`}
            className={`rounded-full border px-2.5 py-0.5 text-xs font-medium ${getCoursePillClass(
              project.course_code
            )}`}
          >
            {COURSE_LABELS[project.course_code]}
          </Link>
          <Badge variant="neutral">{project.industry_domain}</Badge>
          {project.is_highlighted ? (
            <Badge variant="purple">
              <Star className="h-3 w-3 fill-violet-600 text-violet-600" aria-hidden="true" />
              <span>Featured Highlight</span>
            </Badge>
          ) : null}
          <span className="text-xs text-slate-500">
            Published {formatIsoDate(project.published_at)}
          </span>
        </div>

        <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
          {project.title}
        </h1>

        <div className="flex flex-wrap gap-1.5">
          {project.tools_tags.map((tag) => (
            <Link key={tag} href={`/?tag=${encodeURIComponent(tag)}`}>
              <Badge variant="chip" className="hover:border-blue-300 hover:text-blue-700">
                {tag}
              </Badge>
            </Link>
          ))}
        </div>
      </header>

      {/* Main 8/4 Portfolio Layout */}
      <div className="grid gap-8 lg:grid-cols-12">
        <div className="space-y-6 lg:col-span-8">
          {/* Sanitized Screenshot Carousel */}
          {activeShot ? (
            <Card className="overflow-hidden">
              <button
                type="button"
                onClick={() => setLightboxImage(activeShot)}
                className="group relative block aspect-[16/10] w-full bg-slate-100 text-left"
              >
                <SafeImage
                  src={resolveAssetUrl(activeShot.url)}
                  alt={activeShot.caption}
                  className="h-full w-full object-contain"
                  fallbackLabel="Screenshot image unavailable"
                />
                <span className="absolute bottom-3 right-3 inline-flex items-center gap-1 rounded-md bg-slate-900/75 px-2.5 py-1 text-xs font-medium text-white opacity-90 group-hover:opacity-100">
                  <ZoomIn className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>Zoom</span>
                </span>
              </button>
              <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-200 bg-white px-4 py-3">
                <p className="text-xs font-medium text-slate-700">{activeShot.caption}</p>
                {project.screenshots.length > 1 ? (
                  <div className="flex items-center gap-1.5">
                    {project.screenshots.map((shot, idx) => (
                      <button
                        key={shot.id}
                        type="button"
                        onClick={() => setActiveShotIndex(idx)}
                        className={`h-7 rounded border px-2 text-xs font-medium ${
                          idx === activeShotIndex
                            ? "border-blue-600 bg-blue-50 text-blue-700"
                            : "border-slate-200 text-slate-600 hover:bg-slate-50"
                        }`}
                      >
                        #{idx + 1}
                      </button>
                    ))}
                  </div>
                ) : null}
              </div>
            </Card>
          ) : null}

          {/* 4-Section Case Study */}
          <Card>
            <CardContent className="space-y-6 p-6 text-[15px] leading-relaxed text-slate-700">
              <section className="space-y-1.5">
                <h2 className="text-lg font-semibold text-slate-900">
                  Tóm tắt dự án (Executive Summary)
                </h2>
                <p>{project.executive_summary}</p>
              </section>

              <section className="space-y-1.5 border-t border-slate-100 pt-5">
                <h2 className="text-lg font-semibold text-slate-900">
                  Bài toán thực tế (Business Challenge)
                </h2>
                <p>{project.challenge_section}</p>
              </section>

              <section className="space-y-1.5 border-t border-slate-100 pt-5">
                <h2 className="text-lg font-semibold text-slate-900">
                  Giải pháp & Kiến trúc kỹ thuật (Technical Solution)
                </h2>
                <p>{project.solution_section}</p>
              </section>

              <section className="space-y-1.5 border-t border-slate-100 pt-5">
                <h2 className="text-lg font-semibold text-slate-900">
                  Phát hiện chính & Giá trị mang lại (Key Insights)
                </h2>
                <p>{project.insights_section}</p>
              </section>
            </CardContent>
          </Card>
        </div>

        {/* Sticky Sidebar (4 cols): Author Badge + Social Caption */}
        <aside className="space-y-5 lg:sticky lg:top-20 lg:col-span-4 lg:self-start">
          <Card className="border-violet-200 bg-violet-50/30">
            <CardHeader className="pb-3">
              <div className="flex items-center gap-2">
                <Award className="h-5 w-5 text-violet-600" aria-hidden="true" />
                <CardTitle>Author & Verified Badge</CardTitle>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              <div>
                <p className="text-base font-semibold text-slate-900">
                  {project.author_display.display_name}
                </p>
                <p className="text-xs text-slate-600">
                  {project.author_display.subtitle}
                </p>
              </div>

              <div className="rounded-lg border border-violet-200 bg-white p-3">
                <p className="text-xs font-semibold text-violet-900">
                  {project.author_display.badge_name}
                </p>
                <p className="mt-0.5 font-mono text-[11px] text-slate-500">
                  {project.author_display.badge_code}
                </p>
              </div>

              <div className="flex items-start gap-2 rounded-lg border border-emerald-200 bg-emerald-50 p-2.5 text-xs text-emerald-800">
                <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" aria-hidden="true" />
                <span>
                  {project.author_display.attribution_mode === "ANONYMIZED_ORG"
                    ? "Corporate anonymization active: employer details suppressed per student preference."
                    : "Verified Datapot learner project published with explicit student consent."}
                </span>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardTitle>Share This Case Study</CardTitle>
              <CardDescription>
                Ready-to-paste LinkedIn / Facebook summary caption.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              <p className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs leading-relaxed text-slate-700">
                {project.social_caption}
              </p>
              <Button
                type="button"
                variant="secondary"
                className="w-full"
                onClick={() =>
                  void handleCopy(project.social_caption, "social", "Social post caption")
                }
              >
                <Copy className="h-4 w-4" aria-hidden="true" />
                <span>Copy Ready-to-Share Social Post</span>
              </Button>
            </CardContent>
          </Card>
        </aside>
      </div>

      {/* Bottom Discovery Loop: Related Projects */}
      <section className="space-y-4 border-t border-slate-200 pt-8">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-slate-900">
            Dự án cùng khóa học ({COURSE_LABELS[project.course_code]})
          </h2>
          <Button variant="ghost" size="sm" asChild>
            <Link href="/">Khám phá tất cả dự án học viên →</Link>
          </Button>
        </div>

        {related.length === 0 ? (
          <Card className="p-6 text-center">
            <p className="text-sm text-slate-600">
              Khám phá thêm các dự án xuất sắc từ các khóa học khác trên Góc sản phẩm học viên.
            </p>
            <Button size="sm" className="mt-3" asChild>
              <Link href="/">Browse All Published Showcases</Link>
            </Button>
          </Card>
        ) : (
          <div className="grid gap-5 md:grid-cols-3">
            {related.map((item) => (
              <ProjectGalleryCard key={item.public_slug} project={item} />
            ))}
          </div>
        )}
      </section>

      <ScreenshotLightbox
        screenshot={lightboxImage}
        onClose={() => setLightboxImage(null)}
      />
    </div>
  );
}
