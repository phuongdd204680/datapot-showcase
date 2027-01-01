"""FastAPI application factory with CORS, request-ID logging, and uniform error handlers."""

from __future__ import annotations

import logging
import time
import uuid
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import Settings, get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import (
    actor_persona_ctx,
    actor_role_ctx,
    configure_logging,
    request_id_ctx,
)

logger = logging.getLogger("app.http")


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build and configure the FastAPI application instance."""
    cfg = settings or get_settings()
    configure_logging(cfg.log_level)

    app = FastAPI(
        title=cfg.app_name,
        version=cfg.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )
    app.state.settings = cfg

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID"],
    )

    @app.middleware("http")
    async def request_correlation_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        incoming_id = request.headers.get("X-Request-ID", "").strip()
        req_id = incoming_id or f"req_{uuid.uuid4().hex[:12]}"
        persona = request.headers.get("X-Demo-Persona", "").strip() or "public-visitor"

        req_token = request_id_ctx.set(req_id)
        persona_token = actor_persona_ctx.set(persona)
        role_token = actor_role_ctx.set("PUBLIC")
        start = time.perf_counter()

        try:
            response = await call_next(request)
            duration_ms = round((time.perf_counter() - start) * 1000, 2)
            response.headers["X-Request-ID"] = req_id
            resolved_role = getattr(request.state, "actor_role", None)
            if resolved_role:
                actor_role_ctx.set(resolved_role)
            logger.info(
                "HTTP request completed",
                extra={
                    "event": "http.request",
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                },
            )
            return response
        finally:
            request_id_ctx.reset(req_token)
            actor_persona_ctx.reset(persona_token)
            actor_role_ctx.reset(role_token)

    register_exception_handlers(app)
    app.include_router(api_router)
    return app


app = create_app()
