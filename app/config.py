import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://user:password@db:5432/organizations_db"
    )
    API_KEY: str = "test_api_key_12345"

    class Config:
        env_file = ".env"

settings = Settings()
