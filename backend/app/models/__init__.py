"""SQLAlchemy ORM model registry exporting Base and all 9 domain entity models."""

from app.core.database import Base
from app.models.admin_moderation import AdminModeration
from app.models.course import Course
from app.models.generated_content import GeneratedContent
from app.models.privacy_finding import PrivacyFinding
from app.models.project import Project
from app.models.publication_record import PublicationRecord
from app.models.stored_image import StoredImage
from app.models.student import Student
from app.models.student_consent import StudentConsent
from app.models.submission import ProjectSubmission

__all__ = [
    "Base",
    "Course",
    "Student",
    "Project",
    "ProjectSubmission",
    "GeneratedContent",
    "PrivacyFinding",
    "StudentConsent",
    "AdminModeration",
    "PublicationRecord",
    "StoredImage",
]
