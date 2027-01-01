"""Raster image validation, EXIF stripping, sample attachment, and safe local file storage."""

from __future__ import annotations

import io
import re
import uuid
from dataclasses import dataclass
from pathlib import Path

from fastapi import status
from PIL import Image, UnidentifiedImageError

from app.core.config import get_settings
from app.core.errors import DomainError

BLOCKED_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".pbix",
        ".pbit",
        ".xlsx",
        ".xls",
        ".xlsm",
        ".csv",
        ".tsv",
        ".parquet",
        ".sql",
        ".json",
        ".zip",
        ".rar",
        ".7z",
        ".html",
        ".htm",
        ".svg",
        ".exe",
        ".bat",
        ".sh",
        ".pdf",
    }
)

ALLOWED_EXTENSIONS: frozenset[str] = frozenset({".png", ".jpg", ".jpeg", ".webp"})
ALLOWED_PIL_FORMATS: frozenset[str] = frozenset({"PNG", "JPEG", "WEBP"})
SAFE_FILENAME_RE = re.compile(r"^[a-zA-Z0-9_-]+\.(png|jpg|jpeg|webp)$", re.IGNORECASE)

SAMPLE_CATALOG: dict[str, tuple[str, str]] = {
    "sample_pbi_retail": (
        "sample_pbi_retail.png",
        "Power BI Retail Executive Dashboard (synthetic demo sample)",
    ),
    "sample_pbi_corp_unmasked": (
        "sample_pbi_corp_unmasked.png",
        "Corporate Retail Dashboard (demo sample for visual redaction)",
    ),
    "sample_fabric_lakehouse": (
        "sample_fabric_lakehouse.png",
        "Microsoft Fabric Medallion Lakehouse Monitor (synthetic demo sample)",
    ),
    "sample_ai_copilot": (
        "sample_ai_copilot.png",
        "Internal Policy Q&A Copilot Assistant (synthetic demo sample)",
    ),
}


@dataclass(frozen=True)
class StoredImageMetadata:
    id: str
    filename: str
    url: str
    is_redacted: bool
    caption: str

    def to_dict(self) -> dict[str, str | bool]:
        return {
            "id": self.id,
            "filename": self.filename,
            "url": self.url,
            "is_redacted": self.is_redacted,
            "caption": self.caption,
        }


class StorageService:
    """Enforces static raster-only upload policy, EXIF stripping, and safe file reads."""

    def __init__(self, storage_dir: Path | str | None = None, max_upload_mb: int | None = None):
        settings = get_settings()
        self.storage_dir = Path(storage_dir or settings.storage_dir).resolve()
        self.uploads_dir = self.storage_dir / "uploads"
        self.samples_dir = self.storage_dir / "samples"
        self.max_upload_bytes = (max_upload_mb or settings.max_upload_size_mb) * 1024 * 1024
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.samples_dir.mkdir(parents=True, exist_ok=True)

    def validate_and_save_upload(
        self,
        *,
        original_filename: str,
        payload: bytes,
        is_redacted: bool = False,
        caption: str = "",
    ) -> StoredImageMetadata:
        """Validate extension, size, and Pillow magic bytes; re-encode without EXIF."""
        ext = Path(original_filename or "").suffix.lower()
        if ext in BLOCKED_EXTENSIONS or (ext and ext not in ALLOWED_EXTENSIONS):
            raise DomainError(
                code="UNSUPPORTED_FILE_TYPE",
                message=(
                    f"File type '{ext or 'unknown'}' is blocked. Only static raster images "
                    "(PNG, JPG, WEBP) are allowed; raw data/BI files (.pbix, .xlsx, .csv, .svg) are prohibited."
                ),
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                details={"extension": ext},
            )

        if not payload:
            raise DomainError(
                code="INVALID_IMAGE_PAYLOAD",
                message="Uploaded image file is empty.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        if len(payload) > self.max_upload_bytes:
            raise DomainError(
                code="FILE_TOO_LARGE",
                message=f"Image exceeds maximum allowed size of {self.max_upload_bytes // (1024 * 1024)} MB.",
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                details={"size_bytes": len(payload), "max_bytes": self.max_upload_bytes},
            )

        # Verify magic bytes and decode cleanly via Pillow
        try:
            with Image.open(io.BytesIO(payload)) as probe:
                detected_format = (probe.format or "").upper()
                probe.verify()
        except (UnidentifiedImageError, OSError, ValueError) as exc:
            raise DomainError(
                code="INVALID_IMAGE_PAYLOAD",
                message="Uploaded file is not a valid PNG, JPEG, or WEBP raster image.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            ) from exc

        if detected_format not in ALLOWED_PIL_FORMATS:
            raise DomainError(
                code="UNSUPPORTED_FILE_TYPE",
                message=f"Decoded image format '{detected_format}' is not permitted.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                details={"detected_format": detected_format},
            )

        # Re-encode cleanly to strip all EXIF / embedded metadata
        stored_filename = f"{uuid.uuid4().hex}.png"
        target_path = (self.uploads_dir / stored_filename).resolve()
        if not target_path.is_relative_to(self.uploads_dir):
            raise DomainError(
                code="BAD_REQUEST",
                message="Invalid target file path.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        with Image.open(io.BytesIO(payload)) as img:
            clean_mode = "RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB"
            clean_img = img.convert(clean_mode)
            clean_img.save(target_path, format="PNG", optimize=True)

        image_id = f"img-{uuid.uuid4().hex[:8]}"
        return StoredImageMetadata(
            id=image_id,
            filename=stored_filename,
            url=f"/api/v1/files/{stored_filename}",
            is_redacted=is_redacted,
            caption=caption.strip() or "Project Dashboard Screenshot",
        )

    def attach_sample(
        self,
        *,
        sample_key: str,
        is_redacted: bool = False,
        caption: str = "",
    ) -> StoredImageMetadata:
        """Attach one of the pre-generated synthetic demo screenshots."""
        if sample_key not in SAMPLE_CATALOG:
            raise DomainError(
                code="RESOURCE_NOT_FOUND",
                message=f"Unknown synthetic sample key '{sample_key}'.",
                status_code=status.HTTP_404_NOT_FOUND,
                details={"allowed_samples": sorted(SAMPLE_CATALOG.keys())},
            )

        sample_filename, default_caption = SAMPLE_CATALOG[sample_key]
        sample_path = (self.samples_dir / sample_filename).resolve()
        if not sample_path.exists():
            from app.seed.sample_images import ensure_sample_images

            ensure_sample_images(self.samples_dir)

        image_id = f"img-{uuid.uuid4().hex[:8]}"
        return StoredImageMetadata(
            id=image_id,
            filename=sample_filename,
            url=f"/api/v1/files/{sample_filename}",
            is_redacted=is_redacted,
            caption=caption.strip() or default_caption,
        )

    def resolve_readable_file(self, filename: str) -> tuple[Path, str]:
        """Safely locate an uploaded or sample image preventing path traversal."""
        if not SAFE_FILENAME_RE.match(filename):
            raise DomainError(
                code="RESOURCE_NOT_FOUND",
                message="Requested image file was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        for directory in (self.uploads_dir, self.samples_dir):
            candidate = (directory / filename).resolve()
            if candidate.is_relative_to(directory) and candidate.is_file():
                ext = candidate.suffix.lower()
                media_type = {
                    ".png": "image/png",
                    ".jpg": "image/jpeg",
                    ".jpeg": "image/jpeg",
                    ".webp": "image/webp",
                }[ext]
                return candidate, media_type

        raise DomainError(
            code="RESOURCE_NOT_FOUND",
            message="Requested image file was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    def is_sample_filename(self, filename: str) -> bool:
        """Return True when filename matches one of the bundled synthetic demo samples."""
        return any(sample_name == filename for sample_name, _ in SAMPLE_CATALOG.values())

    def delete_uploaded_file(self, filename: str) -> bool:
        """Safely delete an uploaded image from uploads/ (never touching shared samples/)."""
        if not filename or self.is_sample_filename(filename) or not SAFE_FILENAME_RE.match(filename):
            return False
        candidate = (self.uploads_dir / filename).resolve()
        if candidate.is_relative_to(self.uploads_dir) and candidate.is_file():
            try:
                candidate.unlink()
                return True
            except OSError:
                return False
        return False
