"""
Configuration management
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""

    SECRET_KEY: str = "change-me-in-production"
    DATABASE_URL: str = "sqlite+aiosqlite:///./trade_copier.db"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # MT5 Settings
    MT5_TIMEOUT: int = 60000  # milliseconds
    TRADE_CHECK_INTERVAL: float = 1.0  # seconds
    RECONNECT_DELAY: int = 5  # seconds
    MAX_RECONNECT_ATTEMPTS: int = 3

    # Encryption
    ENCRYPTION_KEY: str = None

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
