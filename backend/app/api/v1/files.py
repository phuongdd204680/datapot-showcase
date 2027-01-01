"""Controlled static raster image serving endpoint with publication/owner authorization."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.enums import SubmissionStatus, UserRole
from app.core.errors import DomainError
from app.core.security import ActorContext, get_current_actor
from app.models.project import Project
from app.models.stored_image import StoredImage
from app.models.submission import ProjectSubmission
from app.seed.sample_images import ensure_sample_images
from app.services.storage_service import SAFE_FILENAME_RE, StorageService

router = APIRouter(prefix="/files", tags=["Files"])


def _find_owning_project(db: Session, filename: str) -> Project | None:
    """Locate the project whose screenshots list references `filename`."""
    stmt = (
        select(Project)
        .options(
            joinedload(Project.submission).joinedload(ProjectSubmission.publication_record),
            joinedload(Project.submission).joinedload(ProjectSubmission.consents),
        )
    )
    for project in db.scalars(stmt).unique().all():
        for shot in project.screenshots or []:
            if shot.get("filename") == filename:
                return project
    return None


@router.get("/{filename}")
def get_static_image(
    filename: str,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> Response:
    """Serve validated static raster images enforcing public-only or owner/admin access."""
    if not SAFE_FILENAME_RE.match(filename):
        raise DomainError(
            code="RESOURCE_NOT_FOUND",
            message="Requested image file was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    storage = StorageService()

    if storage.is_sample_filename(filename):
        cache_header = "public, max-age=3600"
        try:
            file_path, media_type = storage.resolve_readable_file(filename)
        except DomainError:
            ensure_sample_images(storage.samples_dir)
            file_path, media_type = storage.resolve_readable_file(filename)
        return FileResponse(
            path=file_path,
            media_type=media_type,
            headers={
                "X-Content-Type-Options": "nosniff",
                "Content-Security-Policy": "default-src 'none'",
                "Cache-Control": cache_header,
            },
        )

    owner_project = _find_owning_project(db, filename)
    if owner_project is None or owner_project.submission is None:
        raise DomainError(
            code="RESOURCE_NOT_FOUND",
            message="Requested image file was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    sub = owner_project.submission
    pub = sub.publication_record
    has_active_consent = any(
        c.is_active and c.withdrawn_at is None for c in (sub.consents or [])
    )
    is_publicly_published = (
        sub.status == SubmissionStatus.PUBLISHED.value
        and pub is not None
        and pub.is_active
        and has_active_consent
    )

    if is_publicly_published:
        cache_header = "public, max-age=3600"
    elif actor.role == UserRole.ADMIN or (
        actor.role == UserRole.STUDENT and actor.student_id == owner_project.student_id
    ):
        cache_header = "private, no-store"
    else:
        raise DomainError(
            code="RESOURCE_NOT_FOUND",
            message="Requested image file was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    headers = {
        "X-Content-Type-Options": "nosniff",
        "Content-Security-Policy": "default-src 'none'",
        "Cache-Control": cache_header,
    }

    try:
        file_path, media_type = storage.resolve_readable_file(filename)
        return FileResponse(path=file_path, media_type=media_type, headers=headers)
    except DomainError:
        stored_img = db.get(StoredImage, filename)
        if stored_img is None:
            raise
        # Rehydrate ephemeral disk cache for subsequent reads
        target_path = (storage.uploads_dir / filename).resolve()
        if target_path.is_relative_to(storage.uploads_dir):
            try:
                target_path.write_bytes(stored_img.content)
            except OSError:
                pass
        return Response(content=stored_img.content, media_type=stored_img.media_type, headers=headers)
