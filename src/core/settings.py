from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # API settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "AI 监测自主工作流平台"
    DEBUG: bool = True
    
    # Database settings
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "password"
    DB_NAME: str = "ai_monitor"
    
    # Redis settings
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0
    
    # Zhipu AI settings
    ZHIPU_API_KEY: str
    ZHIPU_MODEL: str = "glm-4"
    
    # Scheduler settings
    SCHEDULER_INTERVAL: str = "0 9 * * *"  # Every day at 9:00 AM
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
