import React from "react";
import Link from "next/link";
import { Award, Star } from "lucide-react";

import { resolveAssetUrl } from "@/lib/api";
import { getCoursePillClass } from "@/lib/constants";
import { COURSE_LABELS } from "@/lib/formatters";
import type { PublicProjectCardDTO } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { SafeImage } from "@/components/shared/SafeImage";

interface ProjectGalleryCardProps {
  project: PublicProjectCardDTO;
  featuredStyle?: boolean;
}

export function ProjectGalleryCard({
  project,
  featuredStyle = false,
}: ProjectGalleryCardProps): React.JSX.Element {
  const visibleTags = project.tools_tags.slice(0, 3);
  const extraCount = Math.max(0, project.tools_tags.length - 3);

  return (
    <Link href={`/showcase/${project.public_slug}`} className="group block h-full">
      <Card
        className={`flex h-full flex-col overflow-hidden transition-colors duration-150 hover:border-blue-300 ${
          featuredStyle ? "border-violet-200 bg-violet-50/20" : "border-slate-200 bg-white"
        }`}
      >
        <div className="relative aspect-[16/10] border-b border-slate-200 bg-slate-100">
          {project.thumbnail_url ? (
            <SafeImage
              src={resolveAssetUrl(project.thumbnail_url)}
              alt={project.title}
              className="h-full w-full object-cover transition-transform duration-150 group-hover:scale-[1.01]"
              fallbackLabel="Sanitized Dashboard Preview Unavailable"
            />
          ) : (
            <div className="flex h-full items-center justify-center text-xs text-slate-400">
              Sanitized Dashboard Preview
            </div>
          )}

          <span
            className={`absolute left-3 top-3 rounded-full border px-2.5 py-0.5 text-[11px] font-medium ${getCoursePillClass(
              project.course_code
            )}`}
          >
            {COURSE_LABELS[project.course_code]}
          </span>

          {project.is_highlighted ? (
            <span className="absolute right-3 top-3 inline-flex items-center gap-1 rounded-full border border-violet-200 bg-violet-50 px-2.5 py-0.5 text-[11px] font-semibold text-violet-700">
              <Star className="h-3 w-3 fill-violet-600 text-violet-600" aria-hidden="true" />
              <span>Featured</span>
            </span>
          ) : null}
        </div>

        <div className="flex flex-1 flex-col p-4">
          <p className="text-xs font-medium text-slate-500">{project.industry_domain}</p>
          <h3 className="mt-1 line-clamp-2 text-base font-semibold leading-6 text-slate-900 group-hover:text-blue-600">
            {project.title}
          </h3>
          <p className="mt-1.5 line-clamp-2 flex-1 text-sm text-slate-600">
            {project.executive_summary}
          </p>

          <div className="mt-3 flex flex-wrap gap-1.5">
            {visibleTags.map((tag) => (
              <Badge key={tag} variant="chip" className="text-[11px]">
                {tag}
              </Badge>
            ))}
            {extraCount > 0 ? (
              <Badge variant="chip" className="text-[11px]">
                +{extraCount}
              </Badge>
            ) : null}
          </div>

          <div className="mt-4 flex items-center justify-between gap-2 border-t border-slate-100 pt-3">
            <div className="min-w-0">
              <p className="truncate text-xs font-semibold text-slate-900">
                {project.author_display.display_name}
              </p>
              <p className="truncate text-[11px] text-slate-500">
                {project.author_display.subtitle}
              </p>
            </div>
            <span
              title={project.author_display.badge_name}
              className="inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-violet-200 bg-violet-50 text-violet-700"
            >
              <Award className="h-3.5 w-3.5" aria-hidden="true" />
            </span>
          </div>
        </div>
      </Card>
    </Link>
  );
}
