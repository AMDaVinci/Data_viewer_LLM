from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import PostgresDsn


class ServerSettings(BaseSettings):
    host: str = "localhost"
    port: int = 8000


class DatabaseSettings(BaseSettings):
    url: PostgresDsn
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

class PasswordSettings(BaseSettings):
    hash_schema: str

class JwtSettings(BaseSettings):
    secret: str
    algorithm: str
    access_token_expire_minutes: int

class ApiV1Prefix(BaseSettings):
    prefix: str = "/v1"
    auth: str = "/auth"

class ApiPrefix(BaseSettings):
    v1: ApiV1Prefix = ApiV1Prefix()

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(
            ".env.template",
            ".env",
        ),
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="CONFIG__",
    )
    pwd: PasswordSettings
    jwt: JwtSettings
    server: ServerSettings = ServerSettings()
    api: ApiPrefix = ApiPrefix()
    db: DatabaseSettings


settings = Settings()
