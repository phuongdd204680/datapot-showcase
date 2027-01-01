"""Structured privacy-safe stdout logging and request correlation context."""

from __future__ import annotations

import json
import logging
import sys
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

# Context variables scoped per async request lifecycle
request_id_ctx: ContextVar[str] = ContextVar("request_id", default="-")
actor_persona_ctx: ContextVar[str] = ContextVar("actor_persona", default="public-visitor")
actor_role_ctx: ContextVar[str] = ContextVar("actor_role", default="PUBLIC")

# Sensitive keys that must never be written to logs
_REDACTED_KEYS: frozenset[str] = frozenset(
    {
        "matched_excerpt",
        "raw_problem_note",
        "raw_approach_note",
        "raw_insights_note",
        "password",
        "database_url",
        "authorization",
    }
)


def get_request_id() -> str:
    """Return the active request correlation ID."""
    return request_id_ctx.get()


def _sanitize_value(key: str, value: Any) -> Any:
    if key.lower() in _REDACTED_KEYS:
        return "[REDACTED]"
    return value


class StructuredJsonFormatter(logging.Formatter):
    """Single-line JSON formatter with request correlation & privacy redaction."""

    _RESERVED_RECORD_ATTRS: frozenset[str] = frozenset(
        {
            "name",
            "msg",
            "args",
            "levelname",
            "levelno",
            "pathname",
            "filename",
            "module",
            "exc_info",
            "exc_text",
            "stack_info",
            "lineno",
            "funcName",
            "created",
            "msecs",
            "relativeCreated",
            "thread",
            "threadName",
            "processName",
            "process",
            "message",
            "taskName",
            "color_message",
        }
    )

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "request_id": request_id_ctx.get(),
            "actor_persona": actor_persona_ctx.get(),
            "actor_role": actor_role_ctx.get(),
            "message": record.getMessage(),
        }

        for key, value in record.__dict__.items():
            if key not in self._RESERVED_RECORD_ATTRS and not key.startswith("_"):
                payload[key] = _sanitize_value(key, value)

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging(level: str = "INFO") -> None:
    """Configure root logger to emit single-line structured JSON to stdout."""
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredJsonFormatter())

    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    # Align uvicorn access/error logs with structured format
    for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        uv_logger = logging.getLogger(logger_name)
        uv_logger.handlers.clear()
        uv_logger.propagate = True
