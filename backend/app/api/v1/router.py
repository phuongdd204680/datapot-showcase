"""Top-level /api/v1 router aggregator."""

from fastapi import APIRouter

from app.api.v1 import admin, auth, files, gallery, health, projects, stats, submissions

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(projects.router)
api_router.include_router(files.router)
api_router.include_router(submissions.router)
api_router.include_router(admin.router)
api_router.include_router(gallery.router)
api_router.include_router(stats.router)
