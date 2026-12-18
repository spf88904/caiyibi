from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ROOT = Path(__file__).resolve().parents[2]
_ENV_FILE = _BACKEND_ROOT / ".env"


class Settings(BaseSettings):
    # Required from environment (or backend/.env for local only). No DB URL default.
    DATABASE_URL: str
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080
    UPLOAD_DIR: str = ""
    # Comma-separated browser origins for CORS. Empty → localhost H5 defaults.
    FRONTEND_ORIGIN: str = ""

    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def upload_path(self) -> Path:
        raw = (self.UPLOAD_DIR or "").strip()
        path = Path(raw) if raw else _BACKEND_ROOT / "uploads"
        if not path.is_absolute():
            path = _BACKEND_ROOT / path
        return path.resolve()

    @property
    def cors_origins(self) -> list[str]:
        raw = (self.FRONTEND_ORIGIN or "").strip()
        if not raw:
            return [
                "http://localhost:5173",
                "http://127.0.0.1:5173",
            ]
        return [part.strip() for part in raw.split(",") if part.strip()]


settings = Settings()
