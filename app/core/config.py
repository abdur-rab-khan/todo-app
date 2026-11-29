from datetime import UTC, datetime, timedelta

from pydantic import Field
from pydantic_settings import BaseSettings
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    # Postgres DB environment variables
    port: str = Field(validation_alias="PORT")
    user: str = Field(validation_alias="POSTGRES_USER")
    db_name: str = Field(validation_alias="POSTGRES_DB")
    host_name: str = Field(validation_alias="POSTGRES_HOST_NAME")
    password: str = Field(validation_alias="POSTGRES_PASSWORD")

    # JWT environment variables
    jwt_algo: str = Field(validation_alias="JWT_ALO")
    jwt_secret: str = Field(validation_alias="JWT_SECRET")

    refresh_token_expire: int = 15 * 60
    access_token_expire: int = 30 * 24 * 3600

    access_token_path: str = "/"
    refresh_token_path: str = "/auth/refresh"

    model_config = {"env_file": ".env"}

    @property
    def database_url(self) -> str:
        """Single source of truth for the database connection string.

        Both the runtime engine and Alembic's env.py consume this, so the
        credentials are never duplicated (or committed) in alembic.ini.
        """
        return URL.create(
            "postgresql+psycopg",
            username=self.user,
            password=self.password,
            host=self.host_name,
            port=int(self.port),
            database=self.db_name,
        ).render_as_string(hide_password=False)


settings = Settings()  # pyright: ignore[reportCallIssue]
