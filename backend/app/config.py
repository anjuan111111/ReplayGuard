"""应用配置：统一从仓库根目录 .env 读取，本地环境变量优先级更高."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(REPO_ROOT / ".env",),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "ReplayGuard"
    app_version: str = "0.1.0"
    app_env: str = "dev"
    api_host: str = "127.0.0.1"
    api_port: int = 8000

    database_url: str = (
        "mysql+pymysql://replayguard:replayguard123@127.0.0.1:13306/replayguard?charset=utf8mb4"
    )

    litemall_base_url: str = "http://127.0.0.1:18080"
    litemall_admin_url: str = "http://127.0.0.1:19527"
    litemall_h5_url: str = "http://127.0.0.1:16255"

    cors_origins: str = (
        "http://127.0.0.1:5173,http://localhost:5173,"
        "http://127.0.0.1:4173,http://localhost:4173"
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
