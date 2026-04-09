"""
配置管理模块 - 使用 Pydantic Settings 统一管理所有配置
支持从 .env 文件和环境变量加载，敏感信息不硬编码
"""

from pydantic_settings import BaseSettings
from pydantic import field_validator


class Settings(BaseSettings):
    """应用全局配置"""

    # === 目标网站 ===
    TARGET_URL: str = "http://www.panyu.gov.cn/zwgk/rsgk/zkxx/"

    # === HTTP 客户端 ===
    REQUEST_TIMEOUT: int = 30
    MAX_RETRIES: int = 3

    # === 邮件通知 (SMTP) ===
    SMTP_HOST: str = ""
    SMTP_PORT: int = 465
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_RECIPIENT: str = ""

    # === 企业微信通知 ===
    WECHAT_WEBHOOK_URL: str = ""

    # === 钉钉通知 ===
    DINGTALK_WEBHOOK_URL: str = ""
    DINGTALK_SECRET: str = ""

    # === 手机推送 (Server酱) ===
    SERVERCHAN_SENDKEY: str = ""

    # === 手机推送 (Bark) ===
    BARK_URL: str = ""

    # === 数据存储 ===
    STORAGE_PATH: str = "data/announcements.json"

    # === 定时任务调度 ===
    SCHEDULE_HOUR: int = 9
    SCHEDULE_MINUTE: int = 0

    @field_validator("REQUEST_TIMEOUT", "MAX_RETRIES", "SCHEDULE_HOUR", "SCHEDULE_MINUTE")
    @classmethod
    def validate_positive_int(cls, v: int) -> int:
        if v < 0:
            raise ValueError(f"值必须为非负整数，当前值: {v}")
        return v

    @field_validator("SCHEDULE_HOUR")
    @classmethod
    def validate_hour(cls, v: int) -> int:
        if not 0 <= v <= 23:
            raise ValueError(f"SCHEDULE_HOUR 必须在 0-23 之间，当前值: {v}")
        return v

    @field_validator("SCHEDULE_MINUTE")
    @classmethod
    def validate_minute(cls, v: int) -> int:
        if not 0 <= v <= 59:
            raise ValueError(f"SCHEDULE_MINUTE 必须在 0-59 之间，当前值: {v}")
        return v

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
