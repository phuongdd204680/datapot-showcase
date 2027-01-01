"""Comprehensive End-to-End Integration Tests for Scenarios 1-6 (Datapot Showcase)."""

from __future__ import annotations

import io
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings, get_settings
from app.core.database import Base, get_db
from app.main import create_app
from app.seed.seed_data import seed_baseline

OPEN_HEADERS = {"X-Demo-Persona": "student-open-01"}
CORP_HEADERS = {"X-Demo-Persona": "student-corp-01"}
ADMIN_HEADERS = {"X-Demo-Persona": "admin-mod-01"}
PUBLIC_HEADERS = {"X-Demo-Persona": "public-visitor"}


def _make_demo_png_bytes(width: int = 320, height: int = 200) -> bytes:
    """Create a valid synthetic PNG image in memory for multipart upload tests."""
    img = Image.new("RGB", (width, height), color=(37, 99, 235))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _create_clean_power_bi_project(
    client: TestClient,
    headers: dict[str, str] = OPEN_HEADERS,
) -> tuple[str, str]:
    resp = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "course_code": "POWER_BI",
            "industry_domain": "Retail & E-Commerce",
            "tools_tags": ["Power BI", "DAX", "Star Schema", "Power Query"],
            "data_origin": "SYNTHETIC_PUBLIC",
            "attribution_mode": "FULL_PROFILE",
            "raw_problem_note": (
                "Xây dựng dashboard Power BI theo dõi doanh số và tồn kho trên bộ dữ liệu bán lẻ "
                "giả lập nhằm hỗ trợ quản lý cửa hàng ra quyết định nhanh hơn."
            ),
            "raw_approach_note": (
                "Chuẩn hóa dữ liệu bằng Power Query, thiết kế mô hình Star Schema 4 bảng chiều "
                "và viết các hàm DAX Time Intelligence so sánh theo tháng và quý."
            ),
            "raw_insights_note": (
                "Nhận diện nhóm sản phẩm luân chuyển chậm ở khu vực phía Bắc và đề xuất tối ưu "
                "mức tồn kho an toàn cho chu kỳ nhập hàng tiếp theo."
            ),
        },
    )
    assert resp.status_code == 201, resp.text
    body = resp.json()
    return body["project_id"], body["submission_id"]


def _attach_png(
    client: TestClient,
    project_id: str,
    headers: dict[str, str] = OPEN_HEADERS,
) -> dict:
    resp = client.post(
        f"/api/v1/projects/{project_id}/images",
        headers=headers,
        files={"file": ("powerbi_demo.png", _make_demo_png_bytes(), "image/png")},
        data={"is_redacted": "true", "caption": "Power BI Executive Overview"},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()["image"]


# ---------------------------------------------------------------------------
# TEST SCENARIO 1 — Successful publication (Steps 1-16)
# ---------------------------------------------------------------------------
def test_scenario_1_successful_publication_end_to_end(client: TestClient) -> None:
    """Verify full Student -> Simulated AI -> Edit -> Consent -> Admin -> Publish -> Public flow."""
    # Step 1-3: Create Power BI project with description
    project_id, submission_id = _create_clean_power_bi_project(client, OPEN_HEADERS)

    # Step 4: Upload a demo image (real multipart PNG upload)
    uploaded_img = _attach_png(client, project_id, OPEN_HEADERS)
    assert uploaded_img["url"].startswith("/api/v1/files/")
    # Private draft upload is blocked for unauthenticated callers, accessible to owner
    assert client.get(uploaded_img["url"]).status_code == 404
    img_resp = client.get(uploaded_img["url"], headers=OPEN_HEADERS)
    assert img_resp.status_code == 200
    assert img_resp.headers["content-type"] == "image/png"

    # Step 5: Run simulated AI processing
    sim_resp = client.post(
        f"/api/v1/submissions/{submission_id}/simulate-ai",
        headers=OPEN_HEADERS,
        json={"regenerate_mode": "FULL"},
    )
    assert sim_resp.status_code == 200, sim_resp.text
    sim_data = sim_resp.json()
    assert sim_data["status"] == "AI_GENERATED"
    assert sim_data["simulation_metadata"]["simulation"] is True

    # Step 6: Verify generated content
    gc = sim_data["generated_content"]
    assert len(gc["title_candidates"]) == 3
    assert len(gc["selected_title"]) >= 10
    assert len(gc["executive_summary"]) >= 20
    assert len(gc["challenge_section"]) >= 20
    assert len(gc["solution_section"]) >= 20
    assert len(gc["insights_section"]) >= 20
    assert len(gc["social_caption"]) >= 20

    # Step 7: Verify privacy findings (clean synthetic input -> 0 CRITICAL, LOW risk)
    privacy = sim_data["privacy_report"]
    assert privacy["open_critical_count"] == 0
    assert privacy["privacy_risk_level"] == "LOW"
    assert privacy["can_submit_consent"] is True

    # Step 8: Edit generated content
    edited_title = "Tối ưu Báo cáo Doanh số & Tồn kho Bán lẻ với Power BI Star Schema"
    edit_resp = client.patch(
        f"/api/v1/submissions/{submission_id}/content",
        headers=OPEN_HEADERS,
        json={
            "selected_title": edited_title,
            "insights_section": (
                "Báo cáo giúp phát hiện nhanh nhóm hàng luân chuyển chậm và hỗ trợ lập kế hoạch "
                "nhập hàng chính xác hơn dựa trên mô hình dữ liệu Power BI."
            ),
        },
    )
    assert edit_resp.status_code == 200, edit_resp.text
    edited_hash = edit_resp.json()["generated_content"]["content_hash"]
    assert edit_resp.json()["generated_content"]["selected_title"] == edited_title
    assert edit_resp.json()["generated_content"]["is_student_edited"] is True

    # Step 9-10: Confirm student consent & submit for moderation
    consent_resp = client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=OPEN_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "FULL_PROFILE",
            "approved_content_hash": edited_hash,
        },
    )
    assert consent_resp.status_code == 200, consent_resp.text
    assert consent_resp.json()["status"] == "PENDING_REVIEW"
    assert consent_resp.json()["consent_receipt"]["consent_version"] == 1

    # Step 11-12: Open Admin Dashboard & review the submission
    queue_resp = client.get(
        "/api/v1/admin/submissions?status=PENDING_REVIEW",
        headers=ADMIN_HEADERS,
    )
    assert queue_resp.status_code == 200
    assert any(item["submission_id"] == submission_id for item in queue_resp.json()["items"])

    inspector_resp = client.get(
        f"/api/v1/admin/submissions/{submission_id}",
        headers=ADMIN_HEADERS,
    )
    assert inspector_resp.status_code == 200
    inspector = inspector_resp.json()
    assert inspector["active_consent"]["consent_version"] == 1
    assert inspector["generated_content"]["selected_title"] == edited_title

    # Step 13: Approve the submission
    approve_resp = client.post(
        f"/api/v1/admin/submissions/{submission_id}/approve",
        headers=ADMIN_HEADERS,
        json={"note": "Nội dung rõ ràng, ảnh chụp Power BI sạch dữ liệu và có đồng thuận hợp lệ."},
    )
    assert approve_resp.status_code == 200
    assert approve_resp.json()["status"] == "APPROVED"

    # Step 14: Publish the project
    publish_resp = client.post(
        f"/api/v1/admin/submissions/{submission_id}/publish",
        headers=ADMIN_HEADERS,
        json={"is_highlighted": True, "approve_and_publish": False, "note": "Publish showcase"},
    )
    assert publish_resp.status_code == 200, publish_resp.text
    pub_data = publish_resp.json()
    assert pub_data["status"] == "PUBLISHED"
    assert pub_data["reward_issued_now"] is True
    assert pub_data["student_total_points"] == 100
    public_slug = pub_data["publication"]["public_slug"]

    # Step 15-16: Open Public Showcase and verify the published project appears
    gallery_resp = client.get("/api/v1/gallery/projects", headers=PUBLIC_HEADERS)
    assert gallery_resp.status_code == 200
    items = gallery_resp.json()["items"]
    assert any(item["public_slug"] == public_slug and item["title"] == edited_title for item in items)

    detail_resp = client.get(
        f"/api/v1/gallery/projects/{public_slug}",
        headers=PUBLIC_HEADERS,
    )
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["title"] == edited_title
    assert detail["course_code"] == "POWER_BI"
    assert len(detail["screenshots"]) == 1
    assert "raw_problem_note" not in detail
    # Once PUBLISHED, the uploaded image is publicly accessible without auth headers
    assert client.get(uploaded_img["url"]).status_code == 200


# ---------------------------------------------------------------------------
# TEST SCENARIO 2 — Sensitive data detection
# ---------------------------------------------------------------------------
def test_scenario_2_sensitive_data_detection_masking_and_admin_inspection(
    client: TestClient,
) -> None:
    """Verify email, phone, fake API key, and fake company info are detected, masked, and auditable."""
    demo_email = "demo.learner@acme-corp.vn"
    demo_phone = "0987654321"
    fake_api_key = "api key: demo-secret-key-987654"
    fake_company = "Công ty TNHH Sao Việt"

    create_resp = client.post(
        "/api/v1/projects",
        headers=CORP_HEADERS,
        json={
            "course_code": "AI_COPILOT",
            "industry_domain": "Finance & Banking",
            "tools_tags": ["Copilot Studio", "Prompt Engineering", "Python"],
            "data_origin": "ANONYMIZED_WORKPLACE",
            "raw_problem_note": (
                f"Xây dựng trợ lý AI cho {fake_company} để tra cứu quy trình nội bộ nhanh chóng."
            ),
            "raw_approach_note": (
                f"Tích hợp pipeline kiểm thử với cấu hình {fake_api_key} và tài liệu chuẩn hóa."
            ),
            "raw_insights_note": (
                f"Giảm thời gian tìm kiếm chính sách; liên hệ {demo_email} hoặc {demo_phone} để trao đổi."
            ),
        },
    )
    assert create_resp.status_code == 201, create_resp.text
    project_id = create_resp.json()["project_id"]
    submission_id = create_resp.json()["submission_id"]
    _attach_png(client, project_id, CORP_HEADERS)

    # Run Simulated AI -> all 4 sensitive categories must be detected as CRITICAL
    sim_resp = client.post(
        f"/api/v1/submissions/{submission_id}/simulate-ai",
        headers=CORP_HEADERS,
    )
    assert sim_resp.status_code == 200, sim_resp.text
    sim_data = sim_resp.json()
    findings = sim_data["privacy_report"]["findings"]
    detected_rules = {f["rule_code"] for f in findings}
    assert {"PII_EMAIL", "PII_PHONE", "CORP_SECRET", "CORP_NAME"}.issubset(detected_rules)
    assert sim_data["privacy_report"]["privacy_risk_level"] == "HIGH"
    assert sim_data["privacy_report"]["can_submit_consent"] is False

    # Student MUST review/mask before submitting -> unmasked consent fails with 422
    blocked = client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=CORP_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "ANONYMIZED_ORG",
            "approved_content_hash": sim_data["generated_content"]["content_hash"],
        },
    )
    assert blocked.status_code == 422
    assert blocked.json()["error"]["code"] == "UNRESOLVED_CRITICAL_PRIVACY_FINDINGS"

    # Mask all sensitive values
    mask_resp = client.post(
        f"/api/v1/submissions/{submission_id}/privacy/mask",
        headers=CORP_HEADERS,
        json={"mode": "ALL", "finding_ids": []},
    )
    assert mask_resp.status_code == 200, mask_resp.text
    mask_data = mask_resp.json()
    assert mask_data["masked_count"] >= 4
    assert mask_data["privacy_report"]["open_critical_count"] == 0
    assert mask_data["privacy_report"]["can_submit_consent"] is True

    # Sensitive values are masked in proposed public content
    proposed = mask_data["generated_content"]
    combined_proposed = " ".join(
        [
            proposed["selected_title"],
            proposed["executive_summary"],
            proposed["challenge_section"],
            proposed["solution_section"],
            proposed["insights_section"],
            proposed["social_caption"],
        ]
    )
    assert demo_email not in combined_proposed
    assert demo_phone not in combined_proposed
    assert "demo-secret-key-987654" not in combined_proposed
    assert fake_company not in combined_proposed

    # Original submission raw notes are preserved untouched
    stu_detail = client.get(
        f"/api/v1/submissions/{submission_id}",
        headers=CORP_HEADERS,
    ).json()
    assert fake_company in stu_detail["raw_problem_note"]
    assert "demo-secret-key-987654" in stu_detail["raw_approach_note"]
    assert demo_email in stu_detail["raw_insights_note"]
    assert demo_phone in stu_detail["raw_insights_note"]

    # Student signs consent and submits for moderation
    consent_resp = client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=CORP_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "ANONYMIZED_ORG",
            "approved_content_hash": mask_data["content_hash"],
        },
    )
    assert consent_resp.status_code == 200

    # Admin can inspect privacy findings (including MASKED resolution audit records)
    admin_detail = client.get(
        f"/api/v1/admin/submissions/{submission_id}",
        headers=ADMIN_HEADERS,
    )
    assert admin_detail.status_code == 200
    admin_findings = admin_detail.json()["privacy_report"]["findings"]
    masked_rules = {
        f["rule_code"] for f in admin_findings if f["resolution_status"] == "MASKED"
    }
    assert {"PII_EMAIL", "PII_PHONE", "CORP_SECRET", "CORP_NAME"}.issubset(masked_rules)


# ---------------------------------------------------------------------------
# TEST SCENARIO 3 — Revision workflow
# ---------------------------------------------------------------------------
def test_scenario_3_revision_workflow(client: TestClient) -> None:
    """Student submits -> Admin requests revision -> Student edits & resubmits -> Admin approves."""
    project_id, submission_id = _create_clean_power_bi_project(client, OPEN_HEADERS)
    _attach_png(client, project_id, OPEN_HEADERS)
    sim = client.post(
        f"/api/v1/submissions/{submission_id}/simulate-ai",
        headers=OPEN_HEADERS,
    ).json()

    # 1. Student submits (Consent v1)
    c1 = client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=OPEN_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "FULL_PROFILE",
            "approved_content_hash": sim["generated_content"]["content_hash"],
        },
    )
    assert c1.status_code == 200
    assert c1.json()["status"] == "PENDING_REVIEW"

    # 2. Admin requests revision
    rev_note = "Vui lòng bổ sung thêm chi tiết về mô hình Star Schema trong phần Giải pháp."
    rev = client.post(
        f"/api/v1/admin/submissions/{submission_id}/request-revision",
        headers=ADMIN_HEADERS,
        json={"reason_category": "NEED_TECHNICAL_DETAIL", "note": rev_note},
    )
    assert rev.status_code == 200
    assert rev.json()["status"] == "REVISION_REQUESTED"
    assert rev.json()["revision_number"] == 2
    assert rev.json()["latest_feedback"] == rev_note

    # 3. Student edits the project content
    edit = client.patch(
        f"/api/v1/submissions/{submission_id}/content",
        headers=OPEN_HEADERS,
        json={
            "solution_section": (
                "Thiết kế mô hình Star Schema với 1 bảng FactSales và 4 bảng Dimension "
                "(Date, Product, Store, Region), kết hợp Power Query và DAX Time Intelligence."
            )
        },
    )
    assert edit.status_code == 200
    new_hash = edit.json()["generated_content"]["content_hash"]

    # 4. Student resubmits (Consent v2)
    c2 = client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=OPEN_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "FULL_PROFILE",
            "approved_content_hash": new_hash,
        },
    )
    assert c2.status_code == 200
    assert c2.json()["status"] == "PENDING_REVIEW"
    assert c2.json()["consent_receipt"]["consent_version"] == 2

    # 5. Admin approves
    appr = client.post(
        f"/api/v1/admin/submissions/{submission_id}/approve",
        headers=ADMIN_HEADERS,
        json={"note": "Đã bổ sung rõ Star Schema, duyệt nội dung."},
    )
    assert appr.status_code == 200
    assert appr.json()["status"] == "APPROVED"


# ---------------------------------------------------------------------------
# TEST SCENARIO 4 — Rejection workflow
# ---------------------------------------------------------------------------
def test_scenario_4_rejection_workflow(client: TestClient) -> None:
    """Student submits -> Admin rejects with reason -> Verify cannot be published."""
    project_id, submission_id = _create_clean_power_bi_project(client, OPEN_HEADERS)
    _attach_png(client, project_id, OPEN_HEADERS)
    sim = client.post(
        f"/api/v1/submissions/{submission_id}/simulate-ai",
        headers=OPEN_HEADERS,
    ).json()
    client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=OPEN_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "FULL_PROFILE",
            "approved_content_hash": sim["generated_content"]["content_hash"],
        },
    )

    # Admin rejects with reason (short reason rejected with 422)
    short_rej = client.post(
        f"/api/v1/admin/submissions/{submission_id}/reject",
        headers=ADMIN_HEADERS,
        json={"reason_category": "OFF_TOPIC", "note": "short"},
    )
    assert short_rej.status_code == 422

    reason = "Sản phẩm không đáp ứng yêu cầu chuyên môn của khóa học Power BI."
    rej = client.post(
        f"/api/v1/admin/submissions/{submission_id}/reject",
        headers=ADMIN_HEADERS,
        json={"reason_category": "LOW_QUALITY_OR_OFF_TOPIC", "note": reason},
    )
    assert rej.status_code == 200
    assert rej.json()["status"] == "REJECTED"
    assert rej.json()["latest_feedback"] == reason

    # Verify student sees rejection reason & cannot edit
    stu_view = client.get(f"/api/v1/submissions/{submission_id}", headers=OPEN_HEADERS).json()
    assert stu_view["status"] == "REJECTED"
    assert stu_view["latest_feedback"] == reason
    assert (
        client.patch(
            f"/api/v1/submissions/{submission_id}/content",
            headers=OPEN_HEADERS,
            json={"selected_title": "Thử chỉnh sửa sau khi bị từ chối"},
        ).status_code
        == 409
    )

    # Verify it cannot be approved or published (both direct and atomic)
    assert (
        client.post(
            f"/api/v1/admin/submissions/{submission_id}/approve",
            headers=ADMIN_HEADERS,
        ).status_code
        == 409
    )
    assert (
        client.post(
            f"/api/v1/admin/submissions/{submission_id}/publish",
            headers=ADMIN_HEADERS,
            json={"is_highlighted": False, "approve_and_publish": True},
        ).status_code
        == 409
    )

    # Verify absent from public gallery
    gallery = client.get("/api/v1/gallery/projects", headers=PUBLIC_HEADERS).json()
    assert gallery["total"] == 0


# ---------------------------------------------------------------------------
# TEST SCENARIO 5 — Authorization and workflow integrity
# ---------------------------------------------------------------------------
def test_scenario_5_authorization_and_workflow_integrity(client: TestClient) -> None:
    """All unauthorized operations and workflow bypasses must fail."""
    project_id, submission_id = _create_clean_power_bi_project(client, CORP_HEADERS)
    _attach_png(client, project_id, CORP_HEADERS)

    # 1. Student accessing another student's private submission -> 403 across all endpoints
    assert client.get(f"/api/v1/projects/{project_id}", headers=OPEN_HEADERS).status_code == 403
    assert (
        client.get(f"/api/v1/submissions/{submission_id}", headers=OPEN_HEADERS).status_code
        == 403
    )
    assert (
        client.patch(
            f"/api/v1/projects/{project_id}",
            headers=OPEN_HEADERS,
            json={"industry_domain": "Finance & Banking"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/api/v1/submissions/{submission_id}/simulate-ai",
            headers=OPEN_HEADERS,
        ).status_code
        == 403
    )
    assert (
        client.delete(f"/api/v1/projects/{project_id}", headers=OPEN_HEADERS).status_code == 403
    )

    # Run AI as owner -> AI_GENERATED
    sim = client.post(
        f"/api/v1/submissions/{submission_id}/simulate-ai",
        headers=CORP_HEADERS,
    ).json()

    # 2. Publishing without student consent -> 409 (and missing consent checkbox -> 422)
    assert (
        client.post(
            f"/api/v1/admin/submissions/{submission_id}/approve",
            headers=ADMIN_HEADERS,
        ).status_code
        == 409
    )
    assert (
        client.post(
            f"/api/v1/admin/submissions/{submission_id}/publish",
            headers=ADMIN_HEADERS,
            json={"is_highlighted": False, "approve_and_publish": True},
        ).status_code
        == 409
    )
    assert (
        client.post(
            f"/api/v1/submissions/{submission_id}/approve-content",
            headers=CORP_HEADERS,
            json={
                "confirmed_ip_ownership": True,
                "confirmed_data_sanitized": False,
                "confirmed_publish_approval": True,
                "approved_attribution_mode": "FULL_PROFILE",
                "approved_content_hash": sim["generated_content"]["content_hash"],
            },
        ).status_code
        == 422
    )

    # Sign consent -> PENDING_REVIEW
    consent = client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=CORP_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "FULL_PROFILE",
            "approved_content_hash": sim["generated_content"]["content_hash"],
        },
    )
    assert consent.status_code == 200

    # 3. Student approving/rejecting/revising/publishing admin moderation -> 403
    assert (
        client.post(
            f"/api/v1/admin/submissions/{submission_id}/approve",
            headers=CORP_HEADERS,
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/api/v1/admin/submissions/{submission_id}/request-revision",
            headers=CORP_HEADERS,
            json={"reason_category": "NEED_DETAIL", "note": "Student trying to request revision"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/api/v1/admin/submissions/{submission_id}/reject",
            headers=CORP_HEADERS,
            json={"reason_category": "OFF_TOPIC", "note": "Student trying to reject submission"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/api/v1/admin/submissions/{submission_id}/publish",
            headers=CORP_HEADERS,
            json={"is_highlighted": False, "approve_and_publish": False},
        ).status_code
        == 403
    )

    # 4. Publishing without admin approval (PENDING_REVIEW with approve_and_publish=False) -> 409
    no_approval_pub = client.post(
        f"/api/v1/admin/submissions/{submission_id}/publish",
        headers=ADMIN_HEADERS,
        json={"is_highlighted": False, "approve_and_publish": False},
    )
    assert no_approval_pub.status_code == 409
    assert no_approval_pub.json()["error"]["code"] == "INVALID_STATE_TRANSITION"

    # 5. Accessing unpublished projects through public APIs -> 0 in gallery, 404 by slug
    proj_slug = client.get(f"/api/v1/projects/{project_id}", headers=CORP_HEADERS).json()["slug"]
    assert client.get("/api/v1/gallery/projects", headers=PUBLIC_HEADERS).json()["total"] == 0
    assert client.get("/api/v1/gallery/highlights", headers=PUBLIC_HEADERS).json() == []
    assert (
        client.get(f"/api/v1/gallery/projects/{proj_slug}", headers=PUBLIC_HEADERS).status_code
        == 404
    )

    # Approve (still not PUBLISHED) -> still 0 in public gallery
    assert (
        client.post(
            f"/api/v1/admin/submissions/{submission_id}/approve",
            headers=ADMIN_HEADERS,
        ).status_code
        == 200
    )
    assert client.get("/api/v1/gallery/projects", headers=PUBLIC_HEADERS).json()["total"] == 0


# ---------------------------------------------------------------------------
# TEST SCENARIO 6 (API Reliability, Invalid Input, Missing Images & Persistence)
# ---------------------------------------------------------------------------
def test_scenario_6_invalid_inputs_missing_images_and_error_envelopes(
    client: TestClient,
) -> None:
    """Verify invalid inputs, missing image files, and unknown IDs return clean error envelopes."""
    # Missing image file -> 404 standard error envelope
    missing_img = client.get("/api/v1/files/nonexistent_screenshot_12345.png")
    assert missing_img.status_code == 404
    assert missing_img.json()["error"]["code"] == "RESOURCE_NOT_FOUND"

    # Invalid filename / traversal -> 404
    traversal = client.get("/api/v1/files/..secret.png")
    assert traversal.status_code == 404

    # Invalid UUID -> 422 standard error envelope
    bad_uuid = client.get("/api/v1/submissions/not-a-valid-uuid", headers=OPEN_HEADERS)
    assert bad_uuid.status_code == 422
    assert bad_uuid.json()["error"]["code"] == "VALIDATION_ERROR"

    # Unknown public showcase slug -> 404 PROJECT_NOT_PUBLISHED
    bad_slug = client.get("/api/v1/gallery/projects/does-not-exist-slug")
    assert bad_slug.status_code == 404
    assert bad_slug.json()["error"]["code"] == "PROJECT_NOT_PUBLISHED"


def test_scenario_6_database_persistence_across_app_restarts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify data written in one app lifecycle persists cleanly after recreating engine & app."""
    db_file = tmp_path / "datapot_persist.db"
    storage_dir = tmp_path / "storage"
    db_url = f"sqlite+pysqlite:///{db_file.as_posix()}"

    def _build_client() -> tuple[TestClient, object]:
        engine = create_engine(
            db_url,
            connect_args={"check_same_thread": False},
            future=True,
        )

        @event.listens_for(engine, "connect")
        def _fk_on(dbapi_conn, _rec):
            cur = dbapi_conn.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.close()

        Base.metadata.create_all(bind=engine)
        SessionLocal = sessionmaker(
            bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
        )
        with SessionLocal() as seed_sess:
            seed_baseline(seed_sess, samples_dir=storage_dir / "samples")

        monkeypatch.setenv("STORAGE_DIR", str(storage_dir))
        monkeypatch.setenv("APP_ENV", "test")
        monkeypatch.setenv("DEMO_AUTH_ENABLED", "true")
        get_settings.cache_clear()

        app = create_app(
            Settings(
                APP_ENV="test",
                STORAGE_DIR=str(storage_dir),
                DEMO_AUTH_ENABLED=True,
                DATABASE_URL=None,
            )
        )

        def _override_get_db() -> Generator:
            sess = SessionLocal()
            try:
                yield sess
            finally:
                sess.close()

        app.dependency_overrides[get_db] = _override_get_db
        return TestClient(app), engine

    # Lifecycle 1: Create, simulate, consent, approve, and publish
    client1, engine1 = _build_client()
    with client1:
        pid, sid = _create_clean_power_bi_project(client1, OPEN_HEADERS)
        _attach_png(client1, pid, OPEN_HEADERS)
        sim = client1.post(f"/api/v1/submissions/{sid}/simulate-ai", headers=OPEN_HEADERS).json()
        client1.post(
            f"/api/v1/submissions/{sid}/approve-content",
            headers=OPEN_HEADERS,
            json={
                "confirmed_ip_ownership": True,
                "confirmed_data_sanitized": True,
                "confirmed_publish_approval": True,
                "approved_attribution_mode": "FULL_PROFILE",
                "approved_content_hash": sim["generated_content"]["content_hash"],
            },
        )
        pub = client1.post(
            f"/api/v1/admin/submissions/{sid}/publish",
            headers=ADMIN_HEADERS,
            json={"is_highlighted": True, "approve_and_publish": True},
        ).json()
        slug = pub["publication"]["public_slug"]
    engine1.dispose()

    # Lifecycle 2 (simulated server restart): Verify persisted project, gallery, and points
    client2, engine2 = _build_client()
    with client2:
        gallery = client2.get("/api/v1/gallery/projects").json()
        assert gallery["total"] == 1
        assert gallery["items"][0]["public_slug"] == slug

        detail = client2.get(f"/api/v1/gallery/projects/{slug}")
        assert detail.status_code == 200

        stats = client2.get("/api/v1/stats/student", headers=OPEN_HEADERS).json()
        assert stats["showcase_points"] == 100
        assert stats["published_count"] == 1
    engine2.dispose()
    get_settings.cache_clear()
