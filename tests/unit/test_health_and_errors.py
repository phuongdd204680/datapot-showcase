"""Milestone 1 smoke & unit tests for health checks, request IDs, and error envelope."""

from __future__ import annotations

import json
import logging

from fastapi import status
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.errors import DomainError, build_error_payload
from app.core.logging import StructuredJsonFormatter
from app.main import create_app


def _make_client() -> TestClient:
    app = create_app(Settings(APP_ENV="test", DATABASE_URL=None))

    @app.get("/api/v1/_test/domain-error")
    def _raise_domain_error() -> None:
        raise DomainError(
            code="TEST_DOMAIN_ERROR",
            message="Simulated domain rule failure.",
            status_code=status.HTTP_409_CONFLICT,
            details={"reason": "unit_test"},
        )

    return TestClient(app)


def test_health_endpoint_returns_ok_and_request_id() -> None:
    client = _make_client()
    response = client.get("/api/v1/health", headers={"X-Request-ID": "req_custom_01"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "req_custom_01"
    body = response.json()
    assert body["status"] == "ok"
    assert body["environment"] == "test"


def test_health_generates_request_id_when_omitted() -> None:
    client = _make_client()
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.headers["X-Request-ID"].startswith("req_")


def test_unknown_route_returns_standard_error_envelope() -> None:
    client = _make_client()
    response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    body = response.json()
    assert "error" in body
    assert body["error"]["code"] == "RESOURCE_NOT_FOUND"
    assert body["error"]["request_id"] == response.headers["X-Request-ID"]
    assert "message" in body["error"]
    assert "details" in body["error"]


def test_domain_error_returns_standard_error_envelope() -> None:
    client = _make_client()
    response = client.get("/api/v1/_test/domain-error")

    assert response.status_code == 409
    body = response.json()
    assert body == {
        "error": {
            "code": "TEST_DOMAIN_ERROR",
            "message": "Simulated domain rule failure.",
            "request_id": response.headers["X-Request-ID"],
            "details": {"reason": "unit_test"},
        }
    }


def test_build_error_payload_serializer() -> None:
    payload = build_error_payload(
        code="UNRESOLVED_CRITICAL_PRIVACY_FINDINGS",
        message="Blocked",
        request_id="req_abc",
        details={"open_critical_count": 2},
    )
    assert payload == {
        "error": {
            "code": "UNRESOLVED_CRITICAL_PRIVACY_FINDINGS",
            "message": "Blocked",
            "request_id": "req_abc",
            "details": {"open_critical_count": 2},
        }
    }


def test_db_health_returns_503_when_database_url_missing() -> None:
    client = _make_client()
    response = client.get("/api/v1/health/db")

    assert response.status_code == 503
    body = response.json()
    assert body["error"]["code"] == "DATABASE_UNAVAILABLE"


def test_structured_logger_redacts_sensitive_fields() -> None:
    formatter = StructuredJsonFormatter()
    record = logging.LogRecord(
        name="app.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="privacy check",
        args=(),
        exc_info=None,
    )
    record.matched_excerpt = "nam.tran@saoviet.vn"
    record.rule_code = "PII_EMAIL"

    formatted = json.loads(formatter.format(record))
    assert formatted["matched_excerpt"] == "[REDACTED]"
    assert formatted["rule_code"] == "PII_EMAIL"
