from pathlib import Path

from pydantic import BaseModel, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

class ServerSettings(BaseModel):
    host: str = "localhost"
    port: int = 8000


class DatabaseSettings(BaseModel):
    engine: str = "asyncpg"
    name: str
    user: str
    password: str
    host: str
    port: int = 5432
    echo: bool = False
    echo_pool: bool = False
    pool_size: int = 50
    max_overflow: int = 10

    naming_convention: dict[str, str] = {
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }

    def create_pg_url(self) -> str:
        dsn = PostgresDsn(
            f"postgresql+{self.engine}://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"
        )
        return dsn.encoded_string()

    @property
    def async_url(self) -> str:
        return self.create_pg_url()


class PasswordSettings(BaseModel):
    hash_schema: str


class JwtSettings(BaseModel):
    secret: str
    algorithm: str
    access_token_expire_minutes: int


class DirectorySettings(BaseModel):
    upload_dir: str = "./uploads"
    plot_dir: str = "./static/plots"


class LlmSettings(BaseModel):
    host: str = "https://ollama.com"
    model: str = "gpt-oss:120b-cloud"
    api_key: str


class ApiV1Prefix(BaseModel):
    prefix: str = "/v1"
    auth: str = "/auth"
    files: str = "/files"
    analysis: str = "/analysis"
    visualization: str = "/visualization"


class ApiPrefix(BaseModel):
    v1: ApiV1Prefix = ApiV1Prefix()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(BASE_DIR/".env",
                  BASE_DIR/".env.template"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="CONFIG__",
        extra="ignore",
    )
    pwd: PasswordSettings
    jwt: JwtSettings
    directories: DirectorySettings = DirectorySettings()
    llm: LlmSettings
    server: ServerSettings = ServerSettings()
    api: ApiPrefix = ApiPrefix()
    db: DatabaseSettings


settings = Settings()
