"""Student project management & static screenshot upload routers."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, File, Form, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.api.v1.serializers import serialize_submission_full
from app.core.database import get_db
from app.core.enums import (
    AttributionMode,
    CohortType,
    CourseCode,
    PrivacyRiskLevel,
    SubmissionStatus,
)
from app.core.security import ActorContext, get_current_actor, require_student
from app.schemas.project import (
    ImageDeleteResponse,
    ImageUploadResponse,
    MyProjectsResponse,
    ProjectCreateRequest,
    ProjectCreateResponse,
    ProjectSummaryItem,
    ProjectUpdateRequest,
    ScreenshotDTO,
)
from app.schemas.submission import SubmissionFullDetailResponse
from app.services.project_service import ProjectService
from app.services.submission_service import SubmissionService

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post(
    "",
    response_model=ProjectCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_project(
    payload: ProjectCreateRequest,
    actor: ActorContext = Depends(require_student),
    db: Session = Depends(get_db),
) -> ProjectCreateResponse:
    """T01: Create a new student project and initial DRAFT submission."""
    project = ProjectService(db).create_project(
        actor=actor,
        course_code=payload.course_code,
        industry_domain=payload.industry_domain,
        tools_tags=payload.tools_tags,
        data_origin=payload.data_origin,
        attribution_mode=payload.attribution_mode,
        raw_problem_note=payload.raw_problem_note,
        raw_approach_note=payload.raw_approach_note,
        raw_insights_note=payload.raw_insights_note,
    )
    assert project.submission is not None
    return ProjectCreateResponse(
        project_id=project.id,
        submission_id=project.submission.id,
        slug=project.slug,
        course_code=CourseCode(project.course.code),
        cohort_type=CohortType(project.student.cohort_type),
        attribution_mode=AttributionMode(project.attribution_mode),
        status=SubmissionStatus(project.submission.status),
        screenshots=[ScreenshotDTO(**s) for s in (project.screenshots or [])],
        created_at=project.created_at,
    )


@router.get("/mine", response_model=MyProjectsResponse)
def list_my_projects(
    actor: ActorContext = Depends(require_student),
    db: Session = Depends(get_db),
) -> MyProjectsResponse:
    """List all projects belonging to the active Student persona."""
    projects = ProjectService(db).list_my_projects(actor)
    items: list[ProjectSummaryItem] = []
    for project in projects:
        sub = project.submission
        if sub is None:
            continue
        gc = sub.generated_content
        pub = sub.publication_record
        items.append(
            ProjectSummaryItem(
                project_id=project.id,
                submission_id=sub.id,
                slug=project.slug,
                course_code=CourseCode(project.course.code),
                course_name=project.course.name,
                industry_domain=project.industry_domain,
                tools_tags=list(project.tools_tags or []),
                selected_title=gc.selected_title if gc is not None else None,
                status=SubmissionStatus(sub.status),
                privacy_risk_level=PrivacyRiskLevel(sub.privacy_risk_level),
                quality_score=sub.quality_score,
                revision_number=sub.revision_number,
                latest_feedback=sub.latest_feedback,
                public_slug=pub.public_slug if pub is not None and pub.is_active else None,
                updated_at=sub.updated_at,
            )
        )
    return MyProjectsResponse(total=len(items), items=items)


@router.get("/{project_id}", response_model=SubmissionFullDetailResponse)
def get_project_detail(
    project_id: uuid.UUID,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> SubmissionFullDetailResponse:
    """Get full project + submission workflow detail (Owner Student or Admin)."""
    project = ProjectService(db).get_project(actor=actor, project_id=project_id)
    assert project.submission is not None
    submission, quality_eval = SubmissionService(db).get_submission_detail(
        actor=actor, submission_id=project.submission.id
    )
    return serialize_submission_full(submission, quality_eval=quality_eval)


@router.patch("/{project_id}", response_model=SubmissionFullDetailResponse)
def update_project(
    project_id: uuid.UUID,
    payload: ProjectUpdateRequest,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> SubmissionFullDetailResponse:
    """T02: Update raw project notes, tags, or attribution while editable."""
    project = ProjectService(db).update_project(
        actor=actor,
        project_id=project_id,
        course_code=payload.course_code,
        industry_domain=payload.industry_domain,
        tools_tags=payload.tools_tags,
        data_origin=payload.data_origin,
        attribution_mode=payload.attribution_mode,
        raw_problem_note=payload.raw_problem_note,
        raw_approach_note=payload.raw_approach_note,
        raw_insights_note=payload.raw_insights_note,
    )
    assert project.submission is not None
    submission, quality_eval = SubmissionService(db).get_submission_detail(
        actor=actor, submission_id=project.submission.id
    )
    return serialize_submission_full(submission, quality_eval=quality_eval)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_draft_project(
    project_id: uuid.UUID,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> Response:
    """Delete a DRAFT project belonging to the active Student."""
    ProjectService(db).delete_draft_project(actor=actor, project_id=project_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{project_id}/images",
    response_model=ImageUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_project_image(
    project_id: uuid.UUID,
    file: UploadFile | None = File(default=None),
    sample_key: str | None = Form(default=None),
    is_redacted: bool = Form(default=False),
    caption: str = Form(default=""),
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> ImageUploadResponse:
    """Upload a static raster screenshot (PNG/JPG/WEBP <= 5MB) or attach a demo sample."""
    payload = await file.read() if file is not None else None
    original_name = file.filename if file is not None else None

    image_dict, total = ProjectService(db).add_screenshot(
        actor=actor,
        project_id=project_id,
        original_filename=original_name,
        payload=payload,
        sample_key=sample_key,
        is_redacted=is_redacted,
        caption=caption,
    )
    return ImageUploadResponse(
        image=ScreenshotDTO(**image_dict),
        total_screenshots=total,
    )


@router.delete("/{project_id}/images/{image_id}", response_model=ImageDeleteResponse)
def delete_project_image(
    project_id: uuid.UUID,
    image_id: str,
    actor: ActorContext = Depends(get_current_actor),
    db: Session = Depends(get_db),
) -> ImageDeleteResponse:
    """Remove an attached screenshot from an editable project."""
    remaining = ProjectService(db).remove_screenshot(
        actor=actor, project_id=project_id, image_id=image_id
    )
    return ImageDeleteResponse(deleted_image_id=image_id, total_screenshots=remaining)
