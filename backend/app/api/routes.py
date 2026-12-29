"""基础系统接口：健康检查与运行信息（M1 里程碑）."""

from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, status

from ..config import get_settings
from ..database import check_database

api_router = APIRouter()


def _now_iso() -> str:
    return datetime.now(UTC).astimezone().isoformat(timespec="seconds")


@api_router.get("/health", summary="服务健康检查", tags=["system"])
def health() -> dict[str, str]:
    settings = get_settings()
    return {
        "status": "ok",
        "service": "replayguard-api",
        "name": settings.app_name,
        "version": settings.app_version,
        "env": settings.app_env,
        "time": _now_iso(),
    }


@api_router.get("/health/db", summary="平台 MySQL 连通性检查", tags=["system"])
def health_db() -> dict[str, str]:
    result = check_database()
    if result["status"] != "ok":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=result,
        )
    settings = get_settings()
    mask_url = settings.database_url.split("@")[-1] if "@" in settings.database_url else settings.database_url
    return {"status": "ok", "database": mask_url, "time": _now_iso()}


@api_router.get("/system/info", summary="系统信息", tags=["system"])
def system_info() -> dict[str, str]:
    settings = get_settings()
    return {
        "app_name": settings.app_name,
        "app_version": settings.app_version,
        "app_env": settings.app_env,
        "docs_url": "/docs",
        "litemall_base_url": settings.litemall_base_url,
    }
