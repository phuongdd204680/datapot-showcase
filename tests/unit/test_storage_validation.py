"""Unit tests for StorageService raster validation, denylist blocking, and EXIF stripping."""

from __future__ import annotations

import io
from pathlib import Path

import pytest
from PIL import Image

from app.core.errors import DomainError
from app.services.storage_service import StorageService


def _make_png_bytes(with_exif: bool = False) -> bytes:
    img = Image.new("RGB", (64, 64), color=(37, 99, 235))
    buf = io.BytesIO()
    if with_exif:
        exif = img.getexif()
        exif[271] = "SecretWorkstationCamera"
        img.save(buf, format="JPEG", exif=exif)
    else:
        img.save(buf, format="PNG")
    return buf.getvalue()


def test_valid_image_upload_succeeds_and_strips_exif(tmp_path: Path) -> None:
    service = StorageService(storage_dir=tmp_path, max_upload_mb=5)
    payload = _make_png_bytes(with_exif=True)

    meta = service.validate_and_save_upload(
        original_filename="dashboard_shot.jpg",
        payload=payload,
        is_redacted=True,
        caption="Redacted Dashboard",
    )

    assert meta.filename.endswith(".png")
    assert meta.url == f"/api/v1/files/{meta.filename}"
    saved_path, media_type = service.resolve_readable_file(meta.filename)
    assert media_type == "image/png"

    with Image.open(saved_path) as reopened:
        assert len(reopened.getexif()) == 0


@pytest.mark.parametrize(
    "blocked_name",
    ["report.pbix", "payroll.xlsx", "customers.csv", "dataset.parquet", "xss.svg", "dump.zip"],
)
def test_blocked_analytical_and_svg_extensions_rejected(
    tmp_path: Path, blocked_name: str
) -> None:
    service = StorageService(storage_dir=tmp_path, max_upload_mb=5)
    with pytest.raises(DomainError) as exc_info:
        service.validate_and_save_upload(
            original_filename=blocked_name,
            payload=b"dummy-bytes",
        )
    assert exc_info.value.status_code == 422
    assert exc_info.value.code == "UNSUPPORTED_FILE_TYPE"


def test_renamed_non_image_payload_rejected(tmp_path: Path) -> None:
    service = StorageService(storage_dir=tmp_path, max_upload_mb=5)
    with pytest.raises(DomainError) as exc_info:
        service.validate_and_save_upload(
            original_filename="fake_excel_renamed.png",
            payload=b"PK\x03\x04not-a-real-png-spreadsheet",
        )
    assert exc_info.value.status_code == 422
    assert exc_info.value.code == "INVALID_IMAGE_PAYLOAD"


def test_oversized_image_rejected_with_413(tmp_path: Path) -> None:
    service = StorageService(storage_dir=tmp_path, max_upload_mb=1)
    with pytest.raises(DomainError) as exc_info:
        service.validate_and_save_upload(
            original_filename="huge.png",
            payload=b"\x89PNG" + b"0" * (1024 * 1024 + 10),
        )
    assert exc_info.value.status_code == 413
    assert exc_info.value.code == "FILE_TOO_LARGE"


def test_path_traversal_on_file_read_rejected(tmp_path: Path) -> None:
    service = StorageService(storage_dir=tmp_path, max_upload_mb=5)
    with pytest.raises(DomainError) as exc_info:
        service.resolve_readable_file("../../etc/passwd")
    assert exc_info.value.status_code == 404
