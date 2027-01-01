"""Regression tests covering Step 11 remediation fixes (REV-01, REV-05, REV-06, REV-07)."""

from __future__ import annotations

import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.enums import CohortType, CourseCode, DataOrigin
from app.seed.seed_data import seed_demo_projects
from app.simulator.content_generator import generate_content
from app.simulator.types import SimulationInput

OPEN_HEADERS = {"X-Demo-Persona": "student-open-01"}
CORP_HEADERS = {"X-Demo-Persona": "student-corp-01"}
ADMIN_HEADERS = {"X-Demo-Persona": "admin-mod-01"}
PUBLIC_HEADERS = {"X-Demo-Persona": "public-visitor"}


def _make_png() -> bytes:
    img = Image.new("RGB", (240, 160), color=(15, 23, 42))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_rev06_file_authorization_lifecycle_and_orphaned_file_cleanup(
    client: TestClient, tmp_path: Path
) -> None:
    """Private uploads must not be publicly accessible; removed/deleted uploads must be unlinked."""
    created = client.post(
        "/api/v1/projects",
        headers=CORP_HEADERS,
        json={
            "course_code": "POWER_BI",
            "industry_domain": "Retail & E-Commerce",
            "tools_tags": ["Power BI", "DAX"],
            "data_origin": "SYNTHETIC_PUBLIC",
            "attribution_mode": "ANONYMIZED_ORG",
            "raw_problem_note": "Kiểm thử phân quyền truy cập ảnh tĩnh trong suốt vòng đời dự án.",
            "raw_approach_note": "Tải lên ảnh PNG tĩnh và kiểm tra quyền đọc theo trạng thái xuất bản.",
            "raw_insights_note": "Đảm bảo ảnh nháp hoặc ảnh đã gỡ không bao giờ bị truy cập công khai.",
        },
    ).json()
    project_id = created["project_id"]
    submission_id = created["submission_id"]

    # Upload 2 real PNG files
    up1 = client.post(
        f"/api/v1/projects/{project_id}/images",
        headers=CORP_HEADERS,
        files={"file": ("unredacted_secret.png", _make_png(), "image/png")},
        data={"is_redacted": "false", "caption": "Original Unredacted"},
    ).json()["image"]
    up2 = client.post(
        f"/api/v1/projects/{project_id}/images",
        headers=CORP_HEADERS,
        files={"file": ("redacted_clean.png", _make_png(), "image/png")},
        data={"is_redacted": "true", "caption": "Redacted Clean"},
    ).json()["image"]

    uploads_dir = tmp_path / "storage" / "uploads"
    assert (uploads_dir / up1["filename"]).is_file()
    assert (uploads_dir / up2["filename"]).is_file()

    # While DRAFT: Public and other Student get 404; Owner and Admin get 200 with private, no-store
    assert client.get(up1["url"]).status_code == 404
    assert client.get(up1["url"], headers=PUBLIC_HEADERS).status_code == 404
    assert client.get(up1["url"], headers=OPEN_HEADERS).status_code == 404

    owner_get = client.get(up1["url"], headers=CORP_HEADERS)
    assert owner_get.status_code == 200
    assert owner_get.headers["cache-control"] == "private, no-store"

    # Query param persona fallback (for browser <img> tags) works for owner & admin only
    assert client.get(f"{up1['url']}?persona=student-corp-01").status_code == 200
    assert client.get(f"{up1['url']}?persona=admin-mod-01").status_code == 200
    assert client.get(f"{up1['url']}?persona=student-open-01").status_code == 404

    # Deleting unredacted screenshot unlinks it from disk immediately
    del_resp = client.delete(
        f"/api/v1/projects/{project_id}/images/{up1['id']}",
        headers=CORP_HEADERS,
    )
    assert del_resp.status_code == 200
    assert not (uploads_dir / up1["filename"]).exists()
    assert client.get(up1["url"], headers=CORP_HEADERS).status_code == 404

    # Simulate AI, sign consent, and publish -> up2 becomes publicly accessible
    sim = client.post(
        f"/api/v1/submissions/{submission_id}/simulate-ai", headers=CORP_HEADERS
    ).json()
    client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=CORP_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "ANONYMIZED_ORG",
            "approved_content_hash": sim["generated_content"]["content_hash"],
        },
    )
    pub = client.post(
        f"/api/v1/admin/submissions/{submission_id}/publish",
        headers=ADMIN_HEADERS,
        json={"is_highlighted": False, "approve_and_publish": True},
    )
    assert pub.status_code == 200

    public_img = client.get(up2["url"])
    assert public_img.status_code == 200
    assert public_img.headers["cache-control"] == "public, max-age=3600"

    # Student withdraws consent -> UNPUBLISHED -> public image access blocked immediately
    client.post(f"/api/v1/submissions/{submission_id}/withdraw", headers=CORP_HEADERS)
    assert client.get(up2["url"]).status_code == 404
    assert client.get(up2["url"], headers=ADMIN_HEADERS).status_code == 200


def test_rev07_production_kill_switch_blocks_demo_auth(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Settings must reject DEMO_AUTH_ENABLED=true when APP_ENV=production."""
    with pytest.raises(ValidationError, match="DEMO_AUTH_ENABLED cannot be true"):
        Settings(APP_ENV="production", DEMO_AUTH_ENABLED=True, DATABASE_URL=None)

    # Runtime guard also rejects demo personas when demo_auth_enabled is False
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("DEMO_AUTH_ENABLED", "false")
    get_settings.cache_clear()
    try:
        resp = client.get("/api/v1/auth/me", headers=ADMIN_HEADERS)
        assert resp.status_code == 401
        assert resp.json()["error"]["code"] == "DEMO_AUTH_DISABLED"
    finally:
        get_settings.cache_clear()


def test_rev05_bullet_normalization_and_post_mask_excerpt_redaction(
    client: TestClient,
) -> None:
    """Bullet lists normalize cleanly, and masked findings redact matched_excerpt in DB."""
    draft = generate_content(
        SimulationInput(
            course_code=CourseCode.POWER_BI,
            industry_domain="Retail & E-Commerce",
            tools_tags=("Power BI", "DAX"),
            cohort_type=CohortType.OPEN,
            data_origin=DataOrigin.SYNTHETIC_PUBLIC,
            raw_problem_note="- Tổng hợp Excel thủ công\n- Thiếu dữ liệu tồn kho theo vùng",
            raw_approach_note="1. Làm sạch với Power Query\n2. Thiết kế Star Schema",
            raw_insights_note="• Phát hiện hàng tồn chậm\n• Rút ngắn thời gian báo cáo",
            screenshot_count=1,
            has_redacted_screenshot=True,
        )
    )
    assert "\n" not in draft.challenge_section
    assert "- " not in draft.challenge_section
    assert "• " not in draft.insights_section

    # Verify masked findings redact raw secret excerpts in DB/admin inspector
    created = client.post(
        "/api/v1/projects",
        headers=CORP_HEADERS,
        json={
            "course_code": "AI_COPILOT",
            "industry_domain": "Finance & Banking",
            "tools_tags": ["Copilot Studio", "Python"],
            "data_origin": "ANONYMIZED_WORKPLACE",
            "raw_problem_note": "Xây dựng trợ lý kiểm thử nội bộ cho Công ty TNHH Sao Việt.",
            "raw_approach_note": "Kết nối thử nghiệm với api key: sk-demo-secret-9988776655.",
            "raw_insights_note": "Liên hệ demo.user@saoviet.vn để xem kết quả phân tích mẫu.",
        },
    ).json()
    client.post(
        f"/api/v1/projects/{created['project_id']}/images",
        headers=CORP_HEADERS,
        data={"sample_key": "sample_ai_copilot"},
    )
    client.post(f"/api/v1/submissions/{created['submission_id']}/simulate-ai", headers=CORP_HEADERS)
    client.post(
        f"/api/v1/submissions/{created['submission_id']}/privacy/mask",
        headers=CORP_HEADERS,
        json={"mode": "ALL", "finding_ids": []},
    )

    admin_view = client.get(
        f"/api/v1/admin/submissions/{created['submission_id']}",
        headers=ADMIN_HEADERS,
    ).json()
    masked_excerpts = [
        f["matched_excerpt"]
        for f in admin_view["privacy_report"]["findings"]
        if f["resolution_status"] == "MASKED"
    ]
    assert len(masked_excerpts) >= 3
    for excerpt in masked_excerpts:
        assert "sk-demo-secret-9988776655" not in excerpt
        assert "demo.user@saoviet.vn" not in excerpt
        assert "***" in excerpt or excerpt == "[REDACTED]"


def test_rev01_seed_demo_projects_is_idempotent_and_populates_all_workspaces(
    db_session: Session, client: TestClient, tmp_path: Path
) -> None:
    """seed_demo_projects creates 6 synthetic demo projects idempotently across workflows."""
    first_count = seed_demo_projects(db_session, samples_dir=tmp_path / "storage" / "samples")
    assert first_count == 6
    # Second call is a no-op (idempotent)
    assert seed_demo_projects(db_session, samples_dir=tmp_path / "storage" / "samples") == 0

    gallery = client.get("/api/v1/gallery/projects").json()
    assert gallery["total"] == 3
    highlights = client.get("/api/v1/gallery/highlights").json()
    assert len(highlights) == 3

    queue = client.get(
        "/api/v1/admin/submissions?status=PENDING_REVIEW", headers=ADMIN_HEADERS
    ).json()
    assert queue["total"] == 1
