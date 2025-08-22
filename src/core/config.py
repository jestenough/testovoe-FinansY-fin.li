from pathlib import Path

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    # Project
    PROJECT_NAME: str = "fin.li"
    PROJECT_VERSION: str = "1.3.37"

    # Network
    FORCE_HTTPS: bool = False

    # Database
    SQLITE_PATH: str = str(BASE_DIR / "data" / "fin_li.db")
    AUTO_MIGRATE: bool = True
    DB_ECHO: bool = False
    DB_POOL_SIZE: int = 10

    @computed_field(return_type=str)
    @property
    def database_uri(self) -> str:
        prefix = "sqlite+aiosqlite:///"
        return f"{prefix}{self.SQLITE_PATH}"

    @computed_field(return_type=str)
    @property
    def alembic_database_uri(self) -> str:
        prefix = "sqlite:///"
        return f"{prefix}{self.SQLITE_PATH}"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        validate_default=False,
    )


settings = Settings()
