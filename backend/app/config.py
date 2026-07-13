from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Student OS"
    environment: str = "development"
    database_url: str = "sqlite:///./data/student_os.sqlite3"
    frontend_origin: str = "http://localhost:5173"
    openai_model: str = "gpt-4.1-mini"

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env", ".env.local", "../.env.local"),
        env_prefix="",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
