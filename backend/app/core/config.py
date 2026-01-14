import os


def _split_origins(value: str) -> list[str]:
    return [origin.strip() for origin in value.split(",") if origin.strip()]


class Settings:
    def __init__(self) -> None:
        self.database_url = os.getenv("DATABASE_URL", "")
        origins = _split_origins(os.getenv("CORS_ORIGINS", ""))
        self.cors_origins = origins or ["http://localhost:3000"]


settings = Settings()
