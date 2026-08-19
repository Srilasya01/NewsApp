from pydantic import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    GNEWS_API_KEY: Optional[str] = None
    FRONTEND_URL: str = "http://localhost:5173"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
