"use client";

import React, { Suspense, useCallback, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  ArrowRight,
  RotateCcw,
  Search,
  ShieldCheck,
  Sparkles,
  Star,
  X,
} from "lucide-react";

import { usePersona } from "@/context/persona-context";
import {
  fetchGalleryCourses,
  fetchGalleryHighlights,
  fetchGalleryProjects,
  getErrorMessage,
} from "@/lib/api";
import { INDUSTRY_DOMAINS, TOOL_TAG_PRESETS } from "@/lib/constants";
import type {
  CourseCode,
  PublicCourseDTO,
  PublicProjectCardDTO,
} from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { Switch } from "@/components/ui/switch";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { ProjectGalleryCard } from "@/components/showcase/ProjectGalleryCard";

function PublicShowcaseContent(): React.JSX.Element {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { activePersona, setPersona } = usePersona();

  const [courses, setCourses] = useState<PublicCourseDTO[]>([]);
  const [highlights, setHighlights] = useState<PublicProjectCardDTO[]>([]);
  const [projects, setProjects] = useState<PublicProjectCardDTO[]>([]);
  const [totalProjects, setTotalProjects] = useState(0);

  const [searchInput, setSearchInput] = useState(searchParams.get("q") || "");
  const [debouncedQuery, setDebouncedQuery] = useState(searchParams.get("q") || "");
  const [selectedCourse, setSelectedCourse] = useState<string>(
    searchParams.get("course") || "ALL"
  );
  const [selectedDomain, setSelectedDomain] = useState<string>(
    searchParams.get("domain") || "ALL"
  );
  const [selectedTag, setSelectedTag] = useState<string>(
    searchParams.get("tag") || "ALL"
  );
  const [highlightedOnly, setHighlightedOnly] = useState<boolean>(
    searchParams.get("featured") === "true"
  );
  const [sortOrder, setSortOrder] = useState<string>(
    searchParams.get("sort") || "featured_first"
  );

  const [initialLoading, setInitialLoading] = useState(true);
  const [filtering, setFiltering] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // 200ms debounced keyword search
  useEffect(() => {
    const timer = window.setTimeout(() => {
      setDebouncedQuery(searchInput.trim());
    }, 200);
    return () => window.clearTimeout(timer);
  }, [searchInput]);

  // Sync active filters to URL query string
  useEffect(() => {
    const sp = new URLSearchParams();
    if (debouncedQuery) sp.set("q", debouncedQuery);
    if (selectedCourse !== "ALL") sp.set("course", selectedCourse);
    if (selectedDomain !== "ALL") sp.set("domain", selectedDomain);
    if (selectedTag !== "ALL") sp.set("tag", selectedTag);
    if (highlightedOnly) sp.set("featured", "true");
    if (sortOrder !== "featured_first") sp.set("sort", sortOrder);
    const nextUrl = sp.toString() ? `/?${sp.toString()}` : "/";
    router.replace(nextUrl, { scroll: false });
  }, [
    debouncedQuery,
    highlightedOnly,
    router,
    selectedCourse,
    selectedDomain,
    selectedTag,
    sortOrder,
  ]);

  const loadStaticCatalog = useCallback(async () => {
    try {
      const [coursesData, highlightsData] = await Promise.all([
        fetchGalleryCourses(),
        fetchGalleryHighlights(3),
      ]);
      setCourses(coursesData);
      setHighlights(highlightsData);
    } catch {
      // Gallery error banner below handles connectivity failures cleanly
    }
  }, []);

  const loadProjects = useCallback(async () => {
    setFiltering(true);
    setError(null);
    try {
      const res = await fetchGalleryProjects({
        q: debouncedQuery || undefined,
        course_code:
          selectedCourse !== "ALL" ? (selectedCourse as CourseCode) : undefined,
        industry_domain: selectedDomain !== "ALL" ? selectedDomain : undefined,
        tag: selectedTag !== "ALL" ? selectedTag : undefined,
        highlighted_only: highlightedOnly,
        sort: sortOrder,
        page: 1,
        page_size: 24,
      });
      setProjects(res.items);
      setTotalProjects(res.total);
    } catch (err) {
      setError(
        getErrorMessage(err, "Không thể kết nối máy chủ thư viện dự án.")
      );
    } finally {
      setInitialLoading(false);
      setFiltering(false);
    }
  }, [
    debouncedQuery,
    highlightedOnly,
    selectedCourse,
    selectedDomain,
    selectedTag,
    sortOrder,
  ]);

  useEffect(() => {
    void loadStaticCatalog();
  }, [loadStaticCatalog]);

  useEffect(() => {
    void loadProjects();
  }, [loadProjects]);

  const hasActiveFilters =
    Boolean(debouncedQuery) ||
    selectedCourse !== "ALL" ||
    selectedDomain !== "ALL" ||
    selectedTag !== "ALL" ||
    highlightedOnly;

  const clearAllFilters = () => {
    setSearchInput("");
    setDebouncedQuery("");
    setSelectedCourse("ALL");
    setSelectedDomain("ALL");
    setSelectedTag("ALL");
    setHighlightedOnly(false);
    setSortOrder("featured_first");
  };

  const handleShareProjectCTA = () => {
    if (activePersona.role !== "STUDENT") {
      setPersona("student-open-01", { redirect: false });
    }
    router.push("/student/new");
  };

  const totalPublishedAllCourses = courses.reduce(
    (sum, c) => sum + c.published_count,
    0
  );

  return (
    <div className="space-y-8">
      {/* Compact Light-First Editorial Hero */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs sm:p-8">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div className="max-w-2xl space-y-3">
            <div className="flex flex-wrap items-center gap-2">
              <Badge variant="purple">
                <Sparkles className="h-3 w-3" aria-hidden="true" />
                <span>Góc sản phẩm học viên</span>
              </Badge>
              <Badge variant="emerald">
                <ShieldCheck className="h-3 w-3" aria-hidden="true" />
                <span>Verified · Privacy-Safe Showcases</span>
              </Badge>
            </div>
            <h1 className="text-3xl font-bold tracking-tight text-slate-900">
              Góc sản phẩm học viên Datapot
            </h1>
            <p className="text-sm leading-relaxed text-slate-600 sm:text-[15px]">
              Khám phá các báo cáo Power BI, kiến trúc Microsoft Fabric, ứng dụng AI & Copilot
              và dự án Data Analytics thực chiến — tất cả đều đã qua rà soát an toàn dữ liệu,
              được học viên xác nhận đồng thuận và kiểm duyệt bởi đội ngũ Datapot.
            </p>
          </div>

          <div className="flex shrink-0 flex-col gap-2 sm:flex-row lg:flex-col">
            <Button size="lg" onClick={handleShareProjectCTA}>
              <span>Chia sẻ dự án của bạn</span>
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </Button>
            <p className="text-center text-xs text-slate-500">
              {totalPublishedAllCourses} sản phẩm đã được kiểm duyệt & xuất bản
            </p>
          </div>
        </div>
      </section>

      {/* Featured Project Highlights Spotlight (when not filtered) */}
      {!hasActiveFilters && highlights.length > 0 ? (
        <section className="space-y-4">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Star
                className="h-5 w-5 fill-violet-600 text-violet-600"
                aria-hidden="true"
              />
              <h2 className="text-lg font-semibold text-slate-900">
                Sản phẩm học viên tiêu biểu
              </h2>
            </div>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={() => setHighlightedOnly(true)}
            >
              Xem tất cả sản phẩm tiêu biểu →
            </Button>
          </div>
          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {highlights.map((item) => (
              <ProjectGalleryCard
                key={item.public_slug}
                project={item}
                featuredStyle
              />
            ))}
          </div>
        </section>
      ) : null}

      {/* Course Category Tabs + Multi-Facet Search & Filter Toolbar (SCR-PUB-03) */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-center gap-2">
          <Button
            type="button"
            size="sm"
            variant={selectedCourse === "ALL" ? "default" : "secondary"}
            onClick={() => setSelectedCourse("ALL")}
          >
            Tất cả khóa học ({totalPublishedAllCourses})
          </Button>
          {courses.map((course) => (
            <Button
              key={course.code}
              type="button"
              size="sm"
              variant={selectedCourse === course.code ? "default" : "secondary"}
              onClick={() => setSelectedCourse(course.code)}
            >
              {course.name.split("&")[0].trim()} ({course.published_count})
            </Button>
          ))}
        </div>

        <div className="space-y-3 rounded-xl border border-slate-200 bg-white p-4">
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-12">
            <div className="relative lg:col-span-4">
              <Search
                className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
                aria-hidden="true"
              />
              <Input
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
                placeholder="Tìm theo tiêu đề, kỹ năng (DAX, Lakehouse)..."
                aria-label="Search published projects"
                className="pl-9 pr-8"
              />
              {searchInput ? (
                <button
                  type="button"
                  aria-label="Clear search"
                  onClick={() => setSearchInput("")}
                  className="absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-700"
                >
                  <X className="h-3.5 w-3.5" />
                </button>
              ) : null}
            </div>

            <div className="lg:col-span-2">
              <Select value={selectedDomain} onValueChange={setSelectedDomain}>
                <SelectTrigger aria-label="Filter by industry domain">
                  <SelectValue placeholder="Ngành nghề" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="ALL">Tất cả ngành nghề</SelectItem>
                  {INDUSTRY_DOMAINS.map((domain) => (
                    <SelectItem key={domain} value={domain}>
                      {domain}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="lg:col-span-2">
              <Select value={selectedTag} onValueChange={setSelectedTag}>
                <SelectTrigger aria-label="Filter by skill tag">
                  <SelectValue placeholder="Công cụ / Kỹ năng" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="ALL">Tất cả kỹ năng</SelectItem>
                  {TOOL_TAG_PRESETS.map((tag) => (
                    <SelectItem key={tag} value={tag}>
                      {tag}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="lg:col-span-2">
              <Select value={sortOrder} onValueChange={setSortOrder}>
                <SelectTrigger aria-label="Sort published projects">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="featured_first">Tiêu biểu trước</SelectItem>
                  <SelectItem value="newest_first">Mới xuất bản nhất</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <label className="flex cursor-pointer items-center justify-between gap-2 rounded-md border border-slate-200 px-3 py-2 text-xs font-medium text-slate-700 lg:col-span-2">
              <span>Tiêu biểu</span>
              <Switch
                checked={highlightedOnly}
                onCheckedChange={setHighlightedOnly}
              />
            </label>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
            <span>
              Hiển thị <strong className="text-slate-800">{totalProjects}</strong> dự án đã
              xuất bản
            </span>
            {hasActiveFilters ? (
              <Button
                type="button"
                variant="ghost"
                size="sm"
                className="h-7 px-2 text-xs"
                onClick={clearAllFilters}
              >
                <RotateCcw className="h-3 w-3" aria-hidden="true" />
                <span>Clear All Filters</span>
              </Button>
            ) : null}
          </div>
        </div>

        {error ? (
          <ErrorBanner
            title="Không thể tải thư viện dự án"
            message={error}
            onRetry={() => void loadProjects()}
          />
        ) : null}

        {initialLoading ? (
          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {Array.from({ length: 6 }).map((_, idx) => (
              <Card key={idx} className="overflow-hidden">
                <Skeleton className="aspect-[16/10] w-full rounded-none" />
                <div className="space-y-2 p-4">
                  <Skeleton className="h-4 w-24" />
                  <Skeleton className="h-5 w-full" />
                  <Skeleton className="h-4 w-4/5" />
                </div>
              </Card>
            ))}
          </div>
        ) : projects.length === 0 ? (
          <Card className="border-dashed border-slate-300 p-10 text-center">
            <h3 className="text-base font-semibold text-slate-900">
              {hasActiveFilters
                ? "Không tìm thấy dự án đã xuất bản nào khớp với bộ lọc hiện tại"
                : "Thư viện dự án đang được cập nhật"}
            </h3>
            <p className="mx-auto mt-1.5 max-w-md text-sm text-slate-500">
              {hasActiveFilters
                ? "Thử xóa bộ lọc hoặc chuyển sang danh mục khóa học khác để khám phá thêm sản phẩm học viên."
                : "Chỉ những dự án đã qua rà soát an toàn dữ liệu, được học viên xác nhận và Admin duyệt đăng mới xuất hiện tại đây."}
            </p>
            <div className="mt-4 flex flex-wrap justify-center gap-2">
              {hasActiveFilters ? (
                <Button type="button" onClick={clearAllFilters}>
                  Clear All Filters
                </Button>
              ) : (
                <Button type="button" onClick={handleShareProjectCTA}>
                  Be the First Student to Share a Project
                </Button>
              )}
            </div>
          </Card>
        ) : (
          <div
            className={`grid gap-5 transition-opacity md:grid-cols-2 lg:grid-cols-3 ${
              filtering ? "opacity-60" : "opacity-100"
            }`}
          >
            {projects.map((item) => (
              <ProjectGalleryCard key={item.public_slug} project={item} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

export default function PublicShowcaseHomePage(): React.JSX.Element {
  return (
    <Suspense fallback={<Skeleton className="h-96 w-full" />}>
      <PublicShowcaseContent />
    </Suspense>
  );
}
