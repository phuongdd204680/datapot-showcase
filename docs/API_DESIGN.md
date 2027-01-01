# REST API Design Specification — Datapot Showcase

- **Document ID:** `API-DATAPOT-SHOWCASE-03`
- **Author Role:** Senior Solution Architect & Backend Architect
- **Base URL:** `http://localhost:8000/api/v1` (OpenAPI 3.1 auto-generated at `/docs`)
- **Companion Documents:** `docs/ARCHITECTURE.md`, `docs/DATABASE_DESIGN.md`, `docs/STATE_MACHINE.md`, `docs/SECURITY_DESIGN.md`

---

## 1. Global API Conventions

### 1.1 Headers & Demo Persona Authentication
- `Content-Type: application/json` (except `POST /projects/{project_id}/images` which uses `multipart/form-data`).
- `X-Demo-Persona: <persona_key>` — Selects active demo identity (`student-open-01`, `student-corp-01`, `admin-mod-01`, `public-visitor`). Omitting the header defaults to `public-visitor`.
- `X-Request-ID: <uuid>` — Optional correlation header echoed in responses and structured logs.

### 1.2 Standardized Error Envelope
All `4xx` / `5xx` errors return a uniform JSON schema:

```json
{
  "error": {
    "code": "UNRESOLVED_CRITICAL_PRIVACY_FINDINGS",
    "message": "Cannot submit student consent while CRITICAL privacy findings remain open.",
    "details": {
      "open_critical_count": 2,
      "finding_ids": ["9a6c11f0-4a12-4c77-8f1c-100000000001"]
    }
  }
}
```

### 1.3 Endpoint Summary Catalog

| Domain Group | Method | Endpoint Path | Allowed Role | State Effect |
| :--- | :---: | :--- | :---: | :--- |
| **Health & Auth** | `GET` | `/api/v1/health` | `PUBLIC` | Liveness probe |
| **Health & Auth** | `GET` | `/api/v1/health/db` | `PUBLIC` | Database connectivity probe (`503` if unavailable) |
| **Health & Auth** | `GET` | `/api/v1/auth/personas` | `PUBLIC` | List demo personas |
| **Health & Auth** | `GET` | `/api/v1/auth/me` | `ANY` | Active persona & profile |
| **Project Mgmt** | `POST` | `/api/v1/projects` | `STUDENT` | `[*] -> DRAFT` (`T01`) |
| **Project Mgmt** | `GET` | `/api/v1/projects/mine` | `STUDENT` | List owner projects |
| **Project Mgmt** | `GET` | `/api/v1/projects/{project_id}` | `STUDENT` (Owner) / `ADMIN` | Full project & workflow detail |
| **Project Mgmt** | `PATCH` | `/api/v1/projects/{project_id}` | `STUDENT` (Owner) | Update raw notes/tags (`T02`) |
| **Project Mgmt** | `DELETE` | `/api/v1/projects/{project_id}` | `STUDENT` (Owner) | Delete `DRAFT` only |
| **Project Mgmt** | `POST` | `/api/v1/projects/{project_id}/images` | `STUDENT` (Owner) | Upload / attach sample / redact PNG |
| **Project Mgmt** | `DELETE` | `/api/v1/projects/{project_id}/images/{image_id}` | `STUDENT` (Owner) | Remove screenshot |
| **Files** | `GET` | `/api/v1/files/{filename}` | `ANY` | Serve static sanitized raster image |
| **Student Subm.** | `GET` | `/api/v1/submissions/{submission_id}` | `STUDENT` (Owner) / `ADMIN` | Full submission detail |
| **Student Subm.** | `PATCH` | `/api/v1/submissions/{submission_id}/content` | `STUDENT` (Owner) | Edit title/story & re-score (`T04`/`T10`) |
| **Student Subm.** | `POST` | `/api/v1/submissions/{submission_id}/withdraw` | `STUDENT` (Owner) | `PENDING_REVIEW -> DRAFT` (`T06`) or `PUBLISHED -> UNPUBLISHED` (`T14b`) |
| **Simulated AI** | `POST` | `/api/v1/submissions/{submission_id}/simulate-ai` | `STUDENT` (Owner) | `DRAFT -> AI_GENERATED` (`T03`) |
| **Privacy Scan** | `POST` | `/api/v1/submissions/{submission_id}/privacy/scan` | `STUDENT` (Owner) / `ADMIN` | Re-run deterministic privacy scan |
| **Privacy Scan** | `POST` | `/api/v1/submissions/{submission_id}/privacy/mask` | `STUDENT` (Owner) | Mask findings (`ALL` or selected IDs) |
| **Student Approval**| `POST` | `/api/v1/submissions/{submission_id}/approve-content`| `STUDENT` (Owner) | `-> PENDING_REVIEW` (`T05`/`T11`) |
| **Admin Mod.** | `GET` | `/api/v1/admin/submissions` | `ADMIN` | Filterable moderation queue |
| **Admin Mod.** | `GET` | `/api/v1/admin/submissions/{submission_id}` | `ADMIN` | Full moderation & consent inspector |
| **Admin Mod.** | `POST` | `/api/v1/admin/submissions/{submission_id}/approve` | `ADMIN` | `PENDING_REVIEW -> APPROVED` (`T07`) |
| **Admin Mod.** | `POST` | `/api/v1/admin/submissions/{submission_id}/request-revision` | `ADMIN` | `-> REVISION_REQUESTED` (`T08`/`T13`) |
| **Admin Mod.** | `POST` | `/api/v1/admin/submissions/{submission_id}/reject` | `ADMIN` | `PENDING_REVIEW -> REJECTED` (`T09`) |
| **Admin Mod.** | `GET` | `/api/v1/admin/moderation-history` | `ADMIN` | Global chronological audit trail |
| **Publication** | `POST` | `/api/v1/admin/submissions/{submission_id}/publish` | `ADMIN` | `APPROVED -> PUBLISHED` (`T12`, or atomic `T07+T12`) |
| **Publication** | `PATCH` | `/api/v1/admin/publications/{submission_id}/highlight` | `ADMIN` | Toggle `is_highlighted` |
| **Publication** | `POST` | `/api/v1/admin/publications/{submission_id}/unpublish` | `ADMIN` | `PUBLISHED -> UNPUBLISHED` (`T14a`) |
| **Publication** | `POST` | `/api/v1/admin/publications/{submission_id}/restore` | `ADMIN` | `UNPUBLISHED -> APPROVED` (`T15`) |
| **Public Gallery** | `GET` | `/api/v1/gallery/courses` | `PUBLIC` | Course tracks + published counts |
| **Public Gallery** | `GET` | `/api/v1/gallery/highlights` | `PUBLIC` | Featured `PUBLISHED` highlights |
| **Public Gallery** | `GET` | `/api/v1/gallery/projects` | `PUBLIC` | Search & filter `PUBLISHED` gallery |
| **Public Gallery** | `GET` | `/api/v1/gallery/projects/{public_slug}` | `PUBLIC` | Sanitized showcase detail (`404` if not `PUBLISHED`) |
| **Dashboard Stats**| `GET` | `/api/v1/stats/student` | `STUDENT` | Student KPIs, badges & points |
| **Dashboard Stats**| `GET` | `/api/v1/stats/admin` | `ADMIN` | Funnel, category & privacy analytics |

---

## 2. Detailed Endpoint Contracts & JSON Examples

### 2.1 Project Management & Student Submission

#### `POST /api/v1/projects` — Create Project & Initial `DRAFT` Submission
- **Header:** `X-Demo-Persona: student-corp-01`

**Request Body:**
```json
{
  "course_code": "POWER_BI",
  "industry_domain": "Retail & E-Commerce",
  "tools_tags": ["Power BI", "DAX", "Star Schema", "Power Query"],
  "data_origin": "ANONYMIZED_WORKPLACE",
  "attribution_mode": "ANONYMIZED_ORG",
  "raw_problem_note": "Theo dõi doanh thu 12 cửa hàng của Công ty TNHH Sao Việt, trước đây ghép file Excel thủ công mất 2 ngày mỗi tuần.",
  "raw_approach_note": "Làm sạch dữ liệu bằng Power Query, thiết kế mô hình Star Schema 5 bảng chiều và viết nhóm hàm DAX Time Intelligence.",
  "raw_insights_note": "Phát hiện nhóm hàng FMCG tồn kho cao tại miền Trung, tổng doanh thu quý đạt 48.5 tỷ VNĐ. Liên hệ nam.tran@saoviet.vn để xem chi tiết."
}
```

**Response (`201 Created`):**
```json
{
  "project_id": "2c8d4f01-81a0-4e2c-93a1-000000000101",
  "submission_id": "5f91b220-81a0-4e2c-93a1-000000000201",
  "slug": "power-bi-retail-e-commerce-0101",
  "course_code": "POWER_BI",
  "cohort_type": "CORPORATE",
  "attribution_mode": "ANONYMIZED_ORG",
  "status": "DRAFT",
  "screenshots": [],
  "created_at": "2026-12-31T12:00:00Z"
}
```

#### `POST /api/v1/projects/{project_id}/images` — Upload Static Screenshot or Select Demo Sample
- Supports either `multipart/form-data` (`file` = `PNG`/`JPG`/`WEBP` `≤ 5 MB`, `is_redacted` = `true/false`, `caption` = string) **or** `sample_key` (`sample_pbi_retail`, `sample_fabric_lakehouse`, `sample_ai_copilot`) for one-click live demo testing.
- Rejects `.pbix`, `.xlsx`, `.csv`, `.parquet`, `.svg`, `.zip` with `422 UNSUPPORTED_FILE_TYPE`.

**Response (`201 Created`):**
```json
{
  "image": {
    "id": "img-01",
    "filename": "b47d91e2-5d22-4a88-90b1-a881203912ab.png",
    "url": "/api/v1/files/b47d91e2-5d22-4a88-90b1-a881203912ab.png",
    "is_redacted": true,
    "caption": "Tổng quan Dashboard Bán lẻ (đã che logo & KPI gốc)"
  },
  "total_screenshots": 1
}
```

#### `PATCH /api/v1/submissions/{submission_id}/content` — Save Student Content Edits
Updates `selected_title`, structured sections, or `social_caption` while in `AI_GENERATED` or `REVISION_REQUESTED`, recomputing `content_hash`, privacy findings, and `0–100` quality score atomically.

**Request Body:**
```json
{
  "selected_title": "Chuẩn hóa Báo cáo Chuỗi Bán lẻ với Star Schema & DAX trên Power BI",
  "executive_summary": "Dự án chuẩn hóa luồng báo cáo vận hành chuỗi 12 cửa hàng bán lẻ trên Power BI, rút ngắn thời gian tổng hợp dữ liệu hàng tuần.",
  "challenge_section": "Trước khi triển khai, quy trình tổng hợp báo cáo doanh thu và tồn kho thực hiện thủ công trên nhiều tệp Excel rời rạc, tiêu tốn 2 ngày mỗi tuần.",
  "solution_section": "Ứng dụng Power Query để chuẩn hóa dữ liệu đầu vào, thiết kế mô hình Star Schema gồm 5 bảng chiều và xây dựng hệ thống đo lường DAX Time Intelligence.",
  "insights_section": "Giúp nhận diện nhanh tình trạng tồn kho cao ở nhóm ngành hàng FMCG khu vực miền Trung trên [Số liệu kinh doanh đã chuẩn hóa].",
  "social_caption": "Vừa hoàn thành dự án cuối khóa Power BI tại Datapot! Ứng dụng Star Schema và DAX để tự động hóa báo cáo bán lẻ đa cửa hàng. #Datapot #PowerBI #DAX"
}
```

---

### 2.2 Simulated AI Processing

#### `POST /api/v1/submissions/{submission_id}/simulate-ai` — Run Deterministic Python AI Simulator
- **Header:** `X-Demo-Persona: student-corp-01`
- **Request Body:** `{ "regenerate_mode": "FULL" }`

**Response (`200 OK`):**
```json
{
  "submission_id": "5f91b220-81a0-4e2c-93a1-000000000201",
  "status": "AI_GENERATED",
  "engine_version": "sim-rule-v1",
  "generated_content": {
    "title_candidates": [
      "Tối ưu Báo cáo Doanh thu & Tồn kho ngành Bán lẻ với Power BI",
      "Ứng dụng Star Schema & DAX Time Intelligence trong Phân tích Chuỗi Cửa hàng",
      "Từ Tổng hợp Excel Thủ công đến Hệ thống Báo cáo Power BI Tự động"
    ],
    "selected_title": "Tối ưu Báo cáo Doanh thu & Tồn kho ngành Bán lẻ với Power BI",
    "executive_summary": "Dự án ứng dụng Power BI, DAX và Star Schema nhằm tự động hóa báo cáo điều hành trong lĩnh vực Retail & E-Commerce.",
    "challenge_section": "Bài toán đặt ra: Theo dõi doanh thu 12 cửa hàng của Công ty TNHH Sao Việt, trước đây ghép file Excel thủ công mất 2 ngày mỗi tuần.",
    "solution_section": "Giải pháp kỹ thuật: Làm sạch dữ liệu bằng Power Query, thiết kế mô hình Star Schema 5 bảng chiều và viết nhóm hàm DAX Time Intelligence.",
    "insights_section": "Kết quả & Phát hiện: Phát hiện nhóm hàng FMCG tồn kho cao tại miền Trung, tổng doanh thu quý đạt 48.5 tỷ VNĐ. Liên hệ nam.tran@saoviet.vn để xem chi tiết.",
    "social_caption": "Mình vừa hoàn thành dự án thực chiến khóa Power BI tại Datapot! Áp dụng Power Query, Star Schema và DAX để giải quyết bài toán báo cáo chuỗi bán lẻ. #Datapot #PowerBI #DataAnalytics",
    "content_hash": "7d8e1a9f22b44c91e00a19f88312b77c09ab2134e55f67890123abcd4567ef01"
  },
  "privacy_report": {
    "privacy_risk_level": "HIGH",
    "open_critical_count": 3,
    "open_warning_count": 0,
    "can_submit_consent": false,
    "findings": [
      {
        "id": "9a6c11f0-4a12-4c77-8f1c-100000000001",
        "field_name": "challenge_section",
        "rule_code": "CORP_NAME",
        "severity": "CRITICAL",
        "matched_excerpt": "Công ty TNHH Sao Việt",
        "replacement_token": "[Doanh nghiệp Bán lẻ]",
        "resolution_status": "OPEN"
      },
      {
        "id": "9a6c11f0-4a12-4c77-8f1c-100000000002",
        "field_name": "insights_section",
        "rule_code": "CORP_FINANCE",
        "severity": "CRITICAL",
        "matched_excerpt": "48.5 tỷ VNĐ",
        "replacement_token": "[Số liệu kinh doanh đã chuẩn hóa]",
        "resolution_status": "OPEN"
      },
      {
        "id": "9a6c11f0-4a12-4c77-8f1c-100000000003",
        "field_name": "insights_section",
        "rule_code": "PII_EMAIL",
        "severity": "CRITICAL",
        "matched_excerpt": "nam.tran@saoviet.vn",
        "replacement_token": "[Email cá nhân đã ẩn]",
        "resolution_status": "OPEN"
      }
    ]
  },
  "quality_evaluation": {
    "quality_score": 78,
    "quality_band": "GOOD",
    "quality_breakdown": {
      "problem_clarity": 18,
      "technical_specificity": 23,
      "insights_depth": 17,
      "visual_completeness": 20,
      "privacy_readiness": 0
    },
    "improvement_recommendations": [
      "Sử dụng tính năng 'Che tự động' để xử lý 3 thông tin nhạy cảm đang được cảnh báo đỏ (tên công ty, số liệu doanh thu, email).",
      "Nêu rõ thêm quyết định vận hành nào được hỗ trợ từ phát hiện tồn kho FMCG tại miền Trung."
    ]
  }
}
```

---

### 2.3 Privacy Scanning & Sensitive Data Masking

#### `POST /api/v1/submissions/{submission_id}/privacy/scan` — On-Demand Privacy & Quality Scan
Re-evaluates all text sections and returns the updated `privacy_report` and `quality_evaluation` structures shown above.

#### `POST /api/v1/submissions/{submission_id}/privacy/mask` — Mask Sensitive Spans
- **Header:** `X-Demo-Persona: student-corp-01`

**Request Body:**
```json
{
  "mode": "ALL",
  "finding_ids": []
}
```
*(Alternatively, `"mode": "SELECTED"` with specific `"finding_ids": ["..."]`.)*

**Response (`200 OK`):**
```json
{
  "submission_id": "5f91b220-81a0-4e2c-93a1-000000000201",
  "masked_count": 3,
  "content_hash": "a33f90c21b884120de7745c11099ab3210fedcba9876543210abcdef12345678",
  "privacy_report": {
    "privacy_risk_level": "MEDIUM",
    "open_critical_count": 0,
    "open_warning_count": 0,
    "can_submit_consent": true,
    "findings": []
  },
  "quality_evaluation": {
    "quality_score": 93,
    "quality_band": "SHOWCASE_READY"
  }
}
```

---

### 2.4 Student Approval & Publishing Consent

#### `POST /api/v1/submissions/{submission_id}/approve-content` — Sign Consent & Submit for Moderation
- **Header:** `X-Demo-Persona: student-corp-01`

**Request Body:**
```json
{
  "confirmed_ip_ownership": true,
  "confirmed_data_sanitized": true,
  "confirmed_publish_approval": true,
  "approved_attribution_mode": "ANONYMIZED_ORG",
  "approved_content_hash": "a33f90c21b884120de7745c11099ab3210fedcba9876543210abcdef12345678"
}
```

**Response (`200 OK`):**
```json
{
  "submission_id": "5f91b220-81a0-4e2c-93a1-000000000201",
  "status": "PENDING_REVIEW",
  "consent_receipt": {
    "consent_id": "c7100231-90aa-41b2-8c11-000000000301",
    "consent_version": 1,
    "approved_attribution_mode": "ANONYMIZED_ORG",
    "approved_content_hash": "a33f90c21b884120de7745c11099ab3210fedcba9876543210abcdef12345678",
    "consented_at": "2026-12-31T12:04:15Z"
  }
}
```

---

### 2.5 Admin Moderation

#### `GET /api/v1/admin/submissions` — Filterable Moderation Queue
- **Header:** `X-Demo-Persona: admin-mod-01`
- **Query Params:** `?status=PENDING_REVIEW&course_code=POWER_BI&cohort_type=CORPORATE&privacy_risk_level=MEDIUM&sort=oldest_first`

**Response (`200 OK`):**
```json
{
  "total": 1,
  "items": [
    {
      "submission_id": "5f91b220-81a0-4e2c-93a1-000000000201",
      "project_id": "2c8d4f01-81a0-4e2c-93a1-000000000101",
      "selected_title": "Tối ưu Báo cáo Doanh thu & Tồn kho ngành Bán lẻ với Power BI",
      "student_name": "Trần Hoàng Nam",
      "cohort_type": "CORPORATE",
      "cohort_code": "PBI-DN-14",
      "course_code": "POWER_BI",
      "privacy_risk_level": "MEDIUM",
      "quality_score": 93,
      "status": "PENDING_REVIEW",
      "consent_version": 1,
      "submitted_at": "2026-12-31T12:04:15Z"
    }
  ]
}
```

#### `POST /api/v1/admin/submissions/{submission_id}/approve` — Approve Submission (`T07`)
**Request Body:**
```json
{
  "note": "Nội dung chuẩn xác, số liệu doanh nghiệp và email đã được che đầy đủ, ảnh chụp rõ nét."
}
```

**Response (`200 OK`):**
```json
{
  "submission_id": "5f91b220-81a0-4e2c-93a1-000000000201",
  "status": "APPROVED",
  "moderation_event_id": "d8811044-11bb-42c3-9d22-000000000401",
  "reviewed_at": "2026-12-31T12:10:00Z"
}
```

#### `POST /api/v1/admin/submissions/{submission_id}/request-revision` — Request Student Revision (`T08` / `T13`)
**Request Body:**
```json
{
  "reason_category": "VISUAL_REDACTION_NEEDED",
  "note": "Bạn vui lòng dùng công cụ che ảnh để làm mờ mã chi nhánh ở góc phải trên của ảnh Dashboard số 1 rồi xác nhận gửi lại nhé."
}
```

**Response (`200 OK`):**
```json
{
  "submission_id": "5f91b220-81a0-4e2c-93a1-000000000201",
  "status": "REVISION_REQUESTED",
  "revision_number": 2,
  "latest_feedback": "Bạn vui lòng dùng công cụ che ảnh để làm mờ mã chi nhánh ở góc phải trên của ảnh Dashboard số 1 rồi xác nhận gửi lại nhé."
}
```

#### `POST /api/v1/admin/submissions/{submission_id}/reject` — Reject Submission (`T09`)
**Request Body:**
```json
{
  "reason_category": "LOW_QUALITY_OR_OFF_TOPIC",
  "note": "Nội dung gửi lên là ảnh trống và không mô tả bài toán phân tích dữ liệu thuộc khóa học."
}
```

---

### 2.6 Publication & Takedown

#### `POST /api/v1/admin/submissions/{submission_id}/publish` — Publish Approved Project (`T12`)
- Supports publishing an `APPROVED` submission (or atomic `approve_and_publish: true` from `PENDING_REVIEW`, executing `T07` then `T12` in one DB transaction).

**Request Body:**
```json
{
  "is_highlighted": true,
  "approve_and_publish": false,
  "note": "Đưa vào danh sách Sản phẩm tiêu biểu khóa Power BI."
}
```

**Response (`200 OK`):**
```json
{
  "submission_id": "5f91b220-81a0-4e2c-93a1-000000000201",
  "status": "PUBLISHED",
  "publication": {
    "publication_id": "e9922155-22cc-43d4-ae33-000000000501",
    "public_slug": "toi-uu-bao-cao-doanh-thu-ton-kho-ban-le-power-bi-0101",
    "is_highlighted": true,
    "badge_code": "BADGE_PBI_BUILDER",
    "published_at": "2026-12-31T12:12:00Z"
  },
  "reward_issued_now": true,
  "student_total_points": 100
}
```

#### `POST /api/v1/admin/publications/{submission_id}/unpublish` — Administrative Takedown (`T14a`)
**Request Body:**
```json
{
  "reason_category": "CLIENT_CONFIDENTIALITY_REQUEST",
  "note": "Tạm gỡ hiển thị công khai theo yêu cầu rà soát từ bộ phận Đào tạo doanh nghiệp."
}
```

---

### 2.7 Public Gallery (*"Góc sản phẩm học viên"*)

#### `GET /api/v1/gallery/projects` — Search & Filter Strictly `PUBLISHED` Projects
- **Auth:** `PUBLIC` (no persona header required)
- **Query Params:** `?q=Star+Schema&course_code=POWER_BI&industry_domain=Retail+%26+E-Commerce&highlighted_only=false&sort=featured_first&page=1&page_size=12`

**Response (`200 OK`):**
```json
{
  "total": 1,
  "page": 1,
  "page_size": 12,
  "items": [
    {
      "public_slug": "toi-uu-bao-cao-doanh-thu-ton-kho-ban-le-power-bi-0101",
      "title": "Tối ưu Báo cáo Doanh thu & Tồn kho ngành Bán lẻ với Power BI",
      "executive_summary": "Dự án ứng dụng Power BI, DAX và Star Schema nhằm tự động hóa báo cáo điều hành trong lĩnh vực Retail & E-Commerce.",
      "course_code": "POWER_BI",
      "course_name": "Power BI & Business Intelligence",
      "industry_domain": "Retail & E-Commerce",
      "tools_tags": ["Power BI", "DAX", "Star Schema", "Power Query"],
      "thumbnail_url": "/api/v1/files/b47d91e2-5d22-4a88-90b1-a881203912ab.png",
      "author_display": {
        "display_name": "Trần Hoàng Nam",
        "subtitle": "Học viên Khóa Doanh nghiệp · Retail & E-Commerce",
        "attribution_mode": "ANONYMIZED_ORG",
        "badge_code": "BADGE_PBI_BUILDER",
        "badge_name": "Power BI Showcase Builder"
      },
      "is_highlighted": true,
      "published_at": "2026-12-31T12:12:00Z"
    }
  ]
}
```

#### `GET /api/v1/gallery/projects/{public_slug}` — Public Showcase Detail
Returns full sanitized case study (`executive_summary`, `challenge_section`, `solution_section`, `insights_section`, `social_caption`), `screenshots`, `tools_tags`, and `author_display` (strictly omitting raw notes, email, company label if anonymized, and internal moderation records). Any non-`PUBLISHED` slug returns `404 PROJECT_NOT_PUBLISHED`.

---

### 2.8 Dashboard Statistics

#### `GET /api/v1/stats/student` — Student Portal KPIs
- **Header:** `X-Demo-Persona: student-corp-01`

**Response (`200 OK`):**
```json
{
  "student_name": "Trần Hoàng Nam",
  "cohort_type": "CORPORATE",
  "total_submissions": 3,
  "action_required_count": 1,
  "published_count": 1,
  "showcase_points": 100,
  "next_reward_tier_points": 300,
  "earned_badges": [
    {
      "badge_code": "BADGE_PBI_BUILDER",
      "badge_name": "Power BI Showcase Builder",
      "earned_at": "2026-12-31T12:12:00Z"
    }
  ]
}
```

#### `GET /api/v1/stats/admin` — Admin Overview & Operational Analytics
- **Header:** `X-Demo-Persona: admin-mod-01`

**Response (`200 OK`):**
```json
{
  "overview_kpis": {
    "pending_review_count": 2,
    "approved_ready_count": 1,
    "revision_requested_count": 1,
    "published_count": 6,
    "high_privacy_risk_open_count": 1
  },
  "funnel_by_status": {
    "DRAFT": 1,
    "AI_GENERATED": 1,
    "PENDING_REVIEW": 2,
    "REVISION_REQUESTED": 1,
    "APPROVED": 1,
    "PUBLISHED": 6,
    "REJECTED": 1,
    "UNPUBLISHED": 1
  },
  "published_by_course": [
    { "course_code": "POWER_BI", "course_name": "Power BI & Business Intelligence", "published_count": 3 },
    { "course_code": "FABRIC", "course_name": "Microsoft Fabric & Modern Data Engineering", "published_count": 1 },
    { "course_code": "AI_COPILOT", "course_name": "AI, Copilot & Automation", "published_count": 1 },
    { "course_code": "DATA_ANALYTICS", "course_name": "SQL & Data Analytics Fundamentals", "published_count": 1 }
  ],
  "governance_metrics": {
    "approval_rate_percent": 85.7,
    "average_published_quality_score": 91.4,
    "total_sensitive_findings_masked": 19
  }
}
```
