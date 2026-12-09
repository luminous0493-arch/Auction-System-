"""
配置文件
"""
from pydantic_settings import BaseSettings
from typing import List
import os
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """应用设置"""

    # 应用设置
    APP_NAME: str = "Auction Site"
    DEBUG: bool = False
    SECRET_KEY: str = os.getenv("SECRET_KEY", "development-secret-key")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # 数据库设置
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./auction.db")

    # CORS设置
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:3001,http://localhost:3002,http://localhost:8080"

    # 文件上传设置
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_IMAGE_TYPES: str = "image/jpeg,image/png,image/gif"
    UPLOAD_DIR: str = "uploads"

    # 拍卖设置
    MIN_BID_INCREMENT_PERCENT: float = 0.05  # 最小出价加价比例

    class Config:
        env_file = ".env"


settings = Settings()

# 创建上传目录
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)