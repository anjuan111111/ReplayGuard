"""ReplayGuard FastAPI 入口."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import api_router
from .config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title="ReplayGuard API",
        description="接口流量录制回放平台：录制 → 用例 → 回放 → 差异 → 报告",
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(api_router, prefix="/api")

    @application.get("/", include_in_schema=False)
    def root() -> dict[str, str]:
        return {
            "service": "ReplayGuard",
            "version": settings.app_version,
            "docs": "/docs",
            "health": "/api/health",
        }

    return application


app = create_app()
