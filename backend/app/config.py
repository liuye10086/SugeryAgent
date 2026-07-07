"""应用配置 —— 所有环境变量集中管理"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """从 .env / 环境变量自动加载配置"""

    # ── 基础 ──
    APP_NAME: str = "手术咨询 Agent"
    DEBUG: bool = True
    API_PREFIX: str = "/api"

    # ── 数据库 ──
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/surgery_agent"

    # ── Redis ──
    REDIS_URL: str = "redis://localhost:6379/0"

    # ── 阿里云 OSS ──
    OSS_ENDPOINT: str = ""
    OSS_ACCESS_KEY_ID: str = ""
    OSS_ACCESS_KEY_SECRET: str = ""
    OSS_BUCKET_NAME: str = "surgery-agent"

    # ── AI API Keys ──
    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
    QWEN_VL_API_KEY: str = ""  # 阿里云 DashScope API Key
    QWEN_VL_BASE_URL: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    BAIDU_TTS_API_KEY: str = ""
    BAIDU_TTS_SECRET_KEY: str = ""

    # ── 视频处理 ──
    FFMPEG_PATH: str = "ffmpeg"
    UPLOAD_TEMP_DIR: str = "/tmp/surgery_uploads"
    FRAME_SAMPLE_INTERVAL: int = 4  # VLM 抽帧间隔（秒）

    # ── VLM 置信度阈值 ──
    CONFIDENCE_HIGH_THRESHOLD: float = 0.8
    CONFIDENCE_MEDIUM_THRESHOLD: float = 0.5

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
