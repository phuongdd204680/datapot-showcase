"""API integration tests covering end-to-end workflows, invalid submissions, RBAC, and invariants."""

from __future__ import annotations

from fastapi.testclient import TestClient

CORP_HEADERS = {"X-Demo-Persona": "student-corp-01"}
OPEN_HEADERS = {"X-Demo-Persona": "student-open-01"}
ADMIN_HEADERS = {"X-Demo-Persona": "admin-mod-01"}
PUBLIC_HEADERS = {"X-Demo-Persona": "public-visitor"}


def _create_corp_project(client: TestClient) -> dict:
    resp = client.post(
        "/api/v1/projects",
        headers=CORP_HEADERS,
        json={
            "course_code": "POWER_BI",
            "industry_domain": "Retail & E-Commerce",
            "tools_tags": ["Power BI", "DAX", "Star Schema", "Power Query"],
            "data_origin": "ANONYMIZED_WORKPLACE",
            "raw_problem_note": (
                "Theo dõi doanh thu 12 cửa hàng của Công ty TNHH Sao Việt, trước đây ghép file "
                "Excel thủ công mất hai ngày mỗi tuần."
            ),
            "raw_approach_note": (
                "Làm sạch dữ liệu bằng Power Query, thiết kế mô hình Star Schema 5 bảng chiều "
                "và viết nhóm hàm DAX Time Intelligence."
            ),
            "raw_insights_note": (
                "Phát hiện nhóm hàng FMCG tồn kho cao tại miền Trung, tổng doanh thu quý đạt "
                "48.5 tỷ VNĐ. Liên hệ nam.tran@saoviet.vn hoặc SĐT 0912345678."
            ),
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_full_corporate_workflow_revision_publish_reward_and_consent_withdrawal(
    client: TestClient,
) -> None:
    # 1. Create project: CORPORATE cohort auto-defaults attribution to ANONYMIZED_ORG
    created = _create_corp_project(client)
    project_id = created["project_id"]
    submission_id = created["submission_id"]
    assert created["status"] == "DRAFT"
    assert created["cohort_type"] == "CORPORATE"
    assert created["attribution_mode"] == "ANONYMIZED_ORG"

    # 2. Cannot simulate AI before attaching a screenshot (422)
    sim_no_img = client.post(
        f"/api/v1/submissions/{submission_id}/simulate-ai",
        headers=CORP_HEADERS,
        json={"regenerate_mode": "FULL"},
    )
    assert sim_no_img.status_code == 422

    # 3. Blocked .pbix upload rejected (422 UNSUPPORTED_FILE_TYPE)
    bad_upload = client.post(
        f"/api/v1/projects/{project_id}/images",
        headers=CORP_HEADERS,
        files={"file": ("model.pbix", b"raw-powerbi-binary", "application/octet-stream")},
    )
    assert bad_upload.status_code == 422
    assert bad_upload.json()["error"]["code"] == "UNSUPPORTED_FILE_TYPE"

    # 4. Attach synthetic demo sample image
    sample_resp = client.post(
        f"/api/v1/projects/{project_id}/images",
        headers=CORP_HEADERS,
        data={"sample_key": "sample_pbi_retail", "is_redacted": "true"},
    )
    assert sample_resp.status_code == 201
    sample_url = sample_resp.json()["image"]["url"]
    img_fetch = client.get(sample_url)
    assert img_fetch.status_code == 200
    assert img_fetch.headers["X-Content-Type-Options"] == "nosniff"

    # 5. Cannot skip AI simulation directly to consent (409 AI_SIMULATION_REQUIRED)
    skip_consent = client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=CORP_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "ANONYMIZED_ORG",
            "approved_content_hash": "0" * 64,
        },
    )
    assert skip_consent.status_code == 409
    assert skip_consent.json()["error"]["code"] == "AI_SIMULATION_REQUIRED"

    # 6. Run Simulated AI -> AI_GENERATED with required simulation_metadata and CRITICAL findings
    sim_resp = client.post(
        f"/api/v1/submissions/{submission_id}/simulate-ai",
        headers=CORP_HEADERS,
        json={"regenerate_mode": "FULL"},
    )
    assert sim_resp.status_code == 200, sim_resp.text
    sim_data = sim_resp.json()
    assert sim_data["status"] == "AI_GENERATED"
    assert sim_data["simulation_metadata"] == {
        "simulation": True,
        "engine": "rule-based",
        "version": "1.0",
    }
    assert len(sim_data["generated_content"]["title_candidates"]) == 3
    assert sim_data["privacy_report"]["privacy_risk_level"] == "HIGH"
    assert sim_data["privacy_report"]["open_critical_count"] >= 4
    assert sim_data["privacy_report"]["can_submit_consent"] is False
    initial_hash = sim_data["generated_content"]["content_hash"]
    initial_score = sim_data["quality_evaluation"]["quality_score"]

    # 7. Retrieve simulation results via GET /submissions/{id}
    detail_resp = client.get(f"/api/v1/submissions/{submission_id}", headers=CORP_HEADERS)
    assert detail_resp.status_code == 200
    assert detail_resp.json()["simulation_metadata"]["simulation"] is True

    # 8. Consent blocked while CRITICAL findings remain open (422)
    blocked_consent = client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=CORP_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "ANONYMIZED_ORG",
            "approved_content_hash": initial_hash,
        },
    )
    assert blocked_consent.status_code == 422
    assert blocked_consent.json()["error"]["code"] == "UNRESOLVED_CRITICAL_PRIVACY_FINDINGS"

    # 9. One-click Mask All -> clears CRITICAL, preserves original raw_problem_note untouched, raises score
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
    assert mask_data["quality_evaluation"]["quality_score"] > initial_score
    masked_hash = mask_data["content_hash"]

    # Original raw notes remain preserved separately
    after_mask_detail = client.get(f"/api/v1/submissions/{submission_id}", headers=CORP_HEADERS).json()
    assert "Công ty TNHH Sao Việt" in after_mask_detail["raw_problem_note"]
    assert "Công ty TNHH Sao Việt" not in after_mask_detail["generated_content"]["challenge_section"]

    # 10. Stale content hash rejected on consent (422)
    stale_consent = client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=CORP_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "ANONYMIZED_ORG",
            "approved_content_hash": initial_hash,
        },
    )
    assert stale_consent.status_code == 422
    assert stale_consent.json()["error"]["code"] == "INVALID_OR_STALE_STUDENT_CONSENT"

    # 11. Valid Student Consent v1 -> PENDING_REVIEW
    consent_v1 = client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=CORP_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "ANONYMIZED_ORG",
            "approved_content_hash": masked_hash,
        },
    )
    assert consent_v1.status_code == 200, consent_v1.text
    assert consent_v1.json()["status"] == "PENDING_REVIEW"
    assert consent_v1.json()["consent_receipt"]["consent_version"] == 1

    # 12. Editing locked while PENDING_REVIEW (409)
    locked_edit = client.patch(
        f"/api/v1/submissions/{submission_id}/content",
        headers=CORP_HEADERS,
        json={"selected_title": "Thử chỉnh sửa khi đang khóa chờ kiểm duyệt"},
    )
    assert locked_edit.status_code == 409
    assert locked_edit.json()["error"]["code"] == "SUBMISSION_LOCKED_FOR_EDIT"

    # 13. Non-published submission invisible in Public Gallery (Invariant 3)
    gallery_before = client.get("/api/v1/gallery/projects", headers=PUBLIC_HEADERS)
    assert gallery_before.status_code == 200
    assert gallery_before.json()["total"] == 0

    # 14. Admin requests revision (empty/short feedback -> 422; valid -> REVISION_REQUESTED)
    bad_rev = client.post(
        f"/api/v1/admin/submissions/{submission_id}/request-revision",
        headers=ADMIN_HEADERS,
        json={"reason_category": "NEED_DETAIL", "note": "short"},
    )
    assert bad_rev.status_code == 422

    rev_resp = client.post(
        f"/api/v1/admin/submissions/{submission_id}/request-revision",
        headers=ADMIN_HEADERS,
        json={
            "reason_category": "NEED_DETAIL",
            "note": "Vui lòng cập nhật tiêu đề ngắn gọn hơn để làm nổi bật kỹ thuật Star Schema.",
        },
    )
    assert rev_resp.status_code == 200
    assert rev_resp.json()["status"] == "REVISION_REQUESTED"
    assert rev_resp.json()["revision_number"] == 2

    # 15. Student updates title and re-signs Consent v2 -> PENDING_REVIEW
    edit_resp = client.patch(
        f"/api/v1/submissions/{submission_id}/content",
        headers=CORP_HEADERS,
        json={"selected_title": "Chuẩn hóa Báo cáo Chuỗi Bán lẻ với Star Schema & DAX trên Power BI"},
    )
    assert edit_resp.status_code == 200
    v2_hash = edit_resp.json()["generated_content"]["content_hash"]

    consent_v2 = client.post(
        f"/api/v1/submissions/{submission_id}/approve-content",
        headers=CORP_HEADERS,
        json={
            "confirmed_ip_ownership": True,
            "confirmed_data_sanitized": True,
            "confirmed_publish_approval": True,
            "approved_attribution_mode": "ANONYMIZED_ORG",
            "approved_content_hash": v2_hash,
        },
    )
    assert consent_v2.status_code == 200
    assert consent_v2.json()["consent_receipt"]["consent_version"] == 2

    # 16. Admin approves (T07) and publishes (T12) -> +100 points once
    approve_resp = client.post(
        f"/api/v1/admin/submissions/{submission_id}/approve",
        headers=ADMIN_HEADERS,
        json={"note": "Đạt chuẩn nội dung và đã xử lý ẩn danh đầy đủ."},
    )
    assert approve_resp.status_code == 200
    assert approve_resp.json()["status"] == "APPROVED"

    pub_resp = client.post(
        f"/api/v1/admin/submissions/{submission_id}/publish",
        headers=ADMIN_HEADERS,
        json={"is_highlighted": True, "approve_and_publish": False},
    )
    assert pub_resp.status_code == 200, pub_resp.text
    pub_data = pub_resp.json()
    assert pub_data["status"] == "PUBLISHED"
    assert pub_data["reward_issued_now"] is True
    assert pub_data["student_total_points"] == 100
    public_slug = pub_data["publication"]["public_slug"]

    # 17. Verify Public Gallery visibility & ANONYMIZED_ORG masking (zero employer leak)
    gallery_detail = client.get(f"/api/v1/gallery/projects/{public_slug}", headers=PUBLIC_HEADERS)
    assert gallery_detail.status_code == 200
    g_body = gallery_detail.json()
    assert "raw_problem_note" not in g_body
    assert "Sao Việt" not in str(g_body)
    assert "FAB-DN-08" not in str(g_body)
    assert g_body["author_display"]["attribution_mode"] == "ANONYMIZED_ORG"

    # 18. Admin unpublish -> restore -> re-publish MUST NOT duplicate +100 points (BR-09)
    unpub_resp = client.post(
        f"/api/v1/admin/publications/{submission_id}/unpublish",
        headers=ADMIN_HEADERS,
        json={"reason_category": "TEMP_CHECK", "note": "Tạm gỡ để kiểm tra lại ảnh bìa."},
    )
    assert unpub_resp.status_code == 200
    assert unpub_resp.json()["status"] == "UNPUBLISHED"
    assert client.get(f"/api/v1/gallery/projects/{public_slug}").status_code == 404

    restore_resp = client.post(
        f"/api/v1/admin/publications/{submission_id}/restore",
        headers=ADMIN_HEADERS,
        json={"note": "Kiểm tra xong, khôi phục về APPROVED."},
    )
    assert restore_resp.status_code == 200
    assert restore_resp.json()["status"] == "APPROVED"

    repub_resp = client.post(
        f"/api/v1/admin/submissions/{submission_id}/publish",
        headers=ADMIN_HEADERS,
        json={"is_highlighted": False},
    )
    assert repub_resp.status_code == 200
    assert repub_resp.json()["reward_issued_now"] is False
    assert repub_resp.json()["student_total_points"] == 100

    # 19. Student withdraws consent (T14b) -> UNPUBLISHED -> Gallery 404 -> Admin restore blocked (403)
    stu_withdraw = client.post(
        f"/api/v1/submissions/{submission_id}/withdraw",
        headers=CORP_HEADERS,
        json={"reason": "Học viên thu hồi quyền hiển thị công khai."},
    )
    assert stu_withdraw.status_code == 200
    assert stu_withdraw.json()["status"] == "UNPUBLISHED"
    assert client.get(f"/api/v1/gallery/projects/{public_slug}").status_code == 404

    blocked_restore = client.post(
        f"/api/v1/admin/publications/{submission_id}/restore",
        headers=ADMIN_HEADERS,
        json={"note": "Thử khôi phục sau khi học viên thu hồi đồng thuận."},
    )
    assert blocked_restore.status_code == 403
    assert blocked_restore.json()["error"]["code"] == "STUDENT_CONSENT_REVOKED"


def test_rejected_submission_is_terminal_and_awards_zero_points(client: TestClient) -> None:
    resp = client.post(
        "/api/v1/projects",
        headers=OPEN_HEADERS,
        json={
            "course_code": "DATA_ANALYTICS",
            "industry_domain": "General / Education",
            "tools_tags": ["SQL", "Python"],
            "data_origin": "SYNTHETIC_PUBLIC",
            "raw_problem_note": "Phân tích dữ liệu học tập mẫu để kiểm thử quy trình kiểm duyệt từ chối.",
            "raw_approach_note": "Sử dụng SQL tổng hợp bảng điểm giả lập và Python vẽ biểu đồ cơ bản.",
            "raw_insights_note": "Ghi nhận tỷ lệ hoàn thành bài tập theo từng tuần học một cách trực quan.",
        },
    )
    project_id = resp.json()["project_id"]
    submission_id = resp.json()["submission_id"]

    client.post(
        f"/api/v1/projects/{project_id}/images",
        headers=OPEN_HEADERS,
        data={"sample_key": "sample_ai_copilot"},
    )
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

    reject_resp = client.post(
        f"/api/v1/admin/submissions/{submission_id}/reject",
        headers=ADMIN_HEADERS,
        json={
            "reason_category": "LOW_QUALITY_OR_OFF_TOPIC",
            "note": "Dự án không thuộc nội dung khóa học và thiếu phân tích chuyên môn.",
        },
    )
    assert reject_resp.status_code == 200
    assert reject_resp.json()["status"] == "REJECTED"

    # Cannot approve or publish a REJECTED submission (Invariant 4)
    assert (
        client.post(
            f"/api/v1/admin/submissions/{submission_id}/approve", headers=ADMIN_HEADERS
        ).status_code
        == 409
    )
    assert (
        client.post(
            f"/api/v1/admin/submissions/{submission_id}/publish", headers=ADMIN_HEADERS
        ).status_code
        == 409
    )

    # Zero points awarded
    stats = client.get("/api/v1/stats/student", headers=OPEN_HEADERS).json()
    assert stats["showcase_points"] == 0


def test_authorization_and_strict_schema_validation_rules(client: TestClient) -> None:
    # Unknown persona -> 401
    unknown = client.get("/api/v1/auth/me", headers={"X-Demo-Persona": "hacker-999"})
    assert unknown.status_code == 401
    assert unknown.json()["error"]["code"] == "UNKNOWN_DEMO_PERSONA"

    # Public cannot create projects or access admin endpoints -> 403
    assert (
        client.post("/api/v1/projects", headers=PUBLIC_HEADERS, json={}).status_code == 403
    )
    assert client.get("/api/v1/admin/submissions", headers=PUBLIC_HEADERS).status_code == 403

    # Student cannot access admin queue -> 403
    assert (
        client.get("/api/v1/admin/submissions", headers=OPEN_HEADERS).status_code == 403
    )

    # Extra unknown field in payload -> 422 (extra="forbid")
    extra_field = client.post(
        "/api/v1/projects",
        headers=OPEN_HEADERS,
        json={
            "course_code": "POWER_BI",
            "industry_domain": "Retail & E-Commerce",
            "tools_tags": ["Power BI"],
            "unexpected_field": "should_fail",
        },
    )
    assert extra_field.status_code == 422

    # Create project as corporate student; verify cross-student access & admin edit both return 403
    created = _create_corp_project(client)
    project_id = created["project_id"]
    submission_id = created["submission_id"]

    # Another student cannot view or modify corporate student's project
    assert (
        client.get(f"/api/v1/projects/{project_id}", headers=OPEN_HEADERS).status_code == 403
    )
    assert (
        client.post(
            f"/api/v1/submissions/{submission_id}/simulate-ai", headers=OPEN_HEADERS
        ).status_code
        == 403
    )

    # Admin cannot edit student prose directly (403 ADMIN_CONTENT_EDIT_FORBIDDEN)
    admin_edit = client.patch(
        f"/api/v1/submissions/{submission_id}/content",
        headers=ADMIN_HEADERS,
        json={"selected_title": "Admin thử sửa bài học viên trực tiếp"},
    )
    assert admin_edit.status_code == 403
    assert admin_edit.json()["error"]["code"] == "ADMIN_CONTENT_EDIT_FORBIDDEN"

    # Student cannot call admin approve/publish (403 FORBIDDEN_ADMIN_REQUIRED)
    stu_approve = client.post(
        f"/api/v1/admin/submissions/{submission_id}/approve",
        headers=CORP_HEADERS,
    )
    assert stu_approve.status_code == 403
    assert stu_approve.json()["error"]["code"] == "FORBIDDEN_ADMIN_REQUIRED"

    # Admin cannot approve a DRAFT submission without student consent (409)
    premature_approve = client.post(
        f"/api/v1/admin/submissions/{submission_id}/approve",
        headers=ADMIN_HEADERS,
    )
    assert premature_approve.status_code == 409
    assert premature_approve.json()["error"]["code"] == "STUDENT_CONSENT_SUBMISSION_REQUIRED"


def test_atomic_approve_and_publish_queue_stats_and_audit_history(client: TestClient) -> None:
    # Check personas & active actor endpoints
    personas = client.get("/api/v1/auth/personas").json()["personas"]
    assert len(personas) == 4
    me = client.get("/api/v1/auth/me", headers=OPEN_HEADERS).json()
    assert me["role"] == "STUDENT"

    # Create project, attach sample, simulate AI, re-scan privacy, sign consent
    created = client.post(
        "/api/v1/projects",
        headers=OPEN_HEADERS,
        json={
            "course_code": "FABRIC",
            "industry_domain": "Supply Chain & Logistics",
            "tools_tags": ["Microsoft Fabric", "Medallion Architecture", "Direct Lake"],
            "data_origin": "SYNTHETIC_PUBLIC",
            "raw_problem_note": "Xây dựng luồng dữ liệu kho bãi thống nhất để theo dõi tồn kho và giao hàng đúng hạn.",
            "raw_approach_note": "Áp dụng kiến trúc Medallion Lakehouse với Spark Notebook và Direct Lake trên Microsoft Fabric.",
            "raw_insights_note": "Cải thiện độ tươi mới của dữ liệu vận hành và giúp nhận diện nhanh điểm nghẽn tồn kho.",
        },
    ).json()
    project_id = created["project_id"]
    submission_id = created["submission_id"]

    # Student projects list
    mine = client.get("/api/v1/projects/mine", headers=OPEN_HEADERS).json()
    assert mine["total"] == 1

    client.post(
        f"/api/v1/projects/{project_id}/images",
        headers=OPEN_HEADERS,
        data={"sample_key": "sample_fabric_lakehouse"},
    )
    sim = client.post(
        f"/api/v1/submissions/{submission_id}/simulate-ai",
        headers=OPEN_HEADERS,
    ).json()
    scan = client.post(
        f"/api/v1/submissions/{submission_id}/privacy/scan",
        headers=OPEN_HEADERS,
    ).json()
    assert scan["simulation_metadata"]["engine"] == "rule-based"
    assert scan["privacy_report"]["open_critical_count"] == 0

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

    # Admin queue & inspector
    queue = client.get(
        "/api/v1/admin/submissions?status=PENDING_REVIEW&course_code=FABRIC",
        headers=ADMIN_HEADERS,
    ).json()
    assert queue["total"] == 1
    inspector = client.get(
        f"/api/v1/admin/submissions/{submission_id}", headers=ADMIN_HEADERS
    ).json()
    assert inspector["active_consent"]["consent_version"] == 1

    # Atomic Approve & Publish (T07 + T12 in one transaction)
    pub = client.post(
        f"/api/v1/admin/submissions/{submission_id}/publish",
        headers=ADMIN_HEADERS,
        json={"is_highlighted": False, "approve_and_publish": True},
    ).json()
    assert pub["status"] == "PUBLISHED"
    assert pub["reward_issued_now"] is True

    # Toggle highlight
    hl = client.patch(
        f"/api/v1/admin/publications/{submission_id}/highlight",
        headers=ADMIN_HEADERS,
        json={"is_highlighted": True},
    ).json()
    assert hl["is_highlighted"] is True

    # Highlights, courses, admin stats, and global moderation history
    highlights = client.get("/api/v1/gallery/highlights").json()
    assert len(highlights) == 1
    courses = client.get("/api/v1/gallery/courses").json()
    fabric_course = next(c for c in courses if c["code"] == "FABRIC")
    assert fabric_course["published_count"] == 1

    admin_stats = client.get("/api/v1/stats/admin", headers=ADMIN_HEADERS).json()
    assert admin_stats["overview_kpis"]["published_count"] == 1

    history = client.get("/api/v1/admin/moderation-history", headers=ADMIN_HEADERS).json()
    actions = {ev["action"] for ev in history["items"]}
    assert {"CREATE_DRAFT", "RUN_AI", "SUBMIT_CONSENT", "APPROVE", "PUBLISH", "TOGGLE_HIGHLIGHT"}.issubset(
        actions
    )

