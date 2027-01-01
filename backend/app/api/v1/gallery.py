"""Public Showcase Gallery endpoints (strictly PUBLISHED-only projection)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.enums import CourseCode
from app.schemas.gallery import (
    PublicCourseDTO,
    PublicGallerySearchResponse,
    PublicProjectCardDTO,
    PublicProjectDetailDTO,
)
from app.services.gallery_service import GalleryService

router = APIRouter(prefix="/gallery", tags=["Public Gallery"])


@router.get("/courses", response_model=list[PublicCourseDTO])
def list_gallery_courses(db: Session = Depends(get_db)) -> list[PublicCourseDTO]:
    """List active Datapot course tracks with published showcase counts."""
    data = GalleryService(db).list_courses()
    return [PublicCourseDTO(**item) for item in data]


@router.get("/highlights", response_model=list[PublicProjectCardDTO])
def list_gallery_highlights(
    limit: int = Query(default=6, ge=1, le=12),
    db: Session = Depends(get_db),
) -> list[PublicProjectCardDTO]:
    """List featured PUBLISHED highlight projects."""
    data = GalleryService(db).list_highlights(limit=limit)
    return [PublicProjectCardDTO(**item) for item in data]


@router.get("/projects", response_model=PublicGallerySearchResponse)
def search_gallery_projects(
    q: str | None = Query(default=None, max_length=120),
    course_code: CourseCode | None = Query(default=None),
    industry_domain: str | None = Query(default=None, max_length=80),
    tag: str | None = Query(default=None, max_length=40),
    highlighted_only: bool = Query(default=False),
    sort: str = Query(default="featured_first"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
) -> PublicGallerySearchResponse:
    """Search and filter strictly PUBLISHED showcase projects."""
    result = GalleryService(db).search_projects(
        q=q,
        course_code=course_code.value if course_code else None,
        industry_domain=industry_domain,
        tag=tag,
        highlighted_only=highlighted_only,
        sort=sort,
        page=page,
        page_size=page_size,
    )
    return PublicGallerySearchResponse(**result)


@router.get("/projects/{public_slug}", response_model=PublicProjectDetailDTO)
def get_gallery_project_detail(
    public_slug: str,
    db: Session = Depends(get_db),
) -> PublicProjectDetailDTO:
    """Return sanitized public project detail (404 for any non-PUBLISHED project)."""
    detail = GalleryService(db).get_project_detail(public_slug)
    return PublicProjectDetailDTO(**detail)
