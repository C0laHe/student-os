from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Student OS"
    environment: str = "development"
    database_url: str = "sqlite:///./data/student_os.sqlite3"
    frontend_origin: str = "http://localhost:5173"
    extra_cors_origins: str = "http://127.0.0.1:5173"
    google_client_id: str | None = None
    google_client_secret: str | None = None
    google_redirect_uri: str = "http://localhost:8000/api/auth/google/callback"
    google_token_store_path: str = "./data/google_tokens.json"
    openai_model: str = "gpt-4.1-mini"

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env", ".env.local", "../.env.local"),
        env_prefix="",
        extra="ignore",
    )

    @property
    def cors_origins(self) -> list[str]:
        origins = [self.frontend_origin]
        origins.extend(
            origin.strip() for origin in self.extra_cors_origins.split(",") if origin.strip()
        )
        return list(dict.fromkeys(origins))

    @property
    def google_oauth_configured(self) -> bool:
        return bool(
            self.google_client_id and self.google_client_secret and self.google_redirect_uri
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
