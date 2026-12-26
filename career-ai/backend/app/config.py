"""应用配置：全部通过 .env 或环境变量注入，密钥只存在后端。"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # AI 模式：mock（默认）或 api
    ai_mode: str = "mock"
    ai_base_url: str = "https://api.deepseek.com"
    ai_api_key: str = ""
    ai_model: str = "deepseek-chat"
    ai_timeout: int = 30

    # 数据库
    database_url: str = "sqlite:///./career_ai.db"

    # 手机号密码登录：AUTH_SECRET 只能保存在后端环境变量中
    auth_secret: str = ""
    auth_token_days: int = 30

    # CORS
    frontend_origin: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def use_api(self) -> bool:
        """只有显式开启 api 模式且配置了密钥时才调用真实模型。"""
        return self.ai_mode.strip().lower() == "api" and bool(self.ai_api_key.strip())

    @property
    def cors_origins(self) -> list[str]:
        return [item.strip() for item in self.frontend_origin.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
