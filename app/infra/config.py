from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):

    # Postgres
    pg_user: str
    pg_password: str
    pg_host: str
    pg_db: str
    pg_port: int

    # Redis
    redis_host: str
    redis_port: int
    redis_db: int
    redis_groupname: str

    # Streams
    redis_pending_stream: str
    redis_completed_stream: str
    redis_failed_stream: str

    # Workers
    workers_count: int

    # S3
    s3_region: str
    s3_secret_key: str
    s3_access_key: str
    s3_url: str
    s3_bucket: str

    # Storage prefix
    storage_file_prefix: str
    storage_result_prefix: str

    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def pg_url(self):
        return f"postgresql+asyncpg://{self.pg_user}:{self.pg_password}@{self.pg_host}:{self.pg_port}/{self.pg_db}"

    @property
    def redis_settings(self) -> dict:
        return {
            "host": self.redis_host,
            "port": self.redis_port,
            "db": self.redis_db,
        }

    model_config = SettingsConfigDict(env_file=".env")


@lru_cache(1)
def get_config() -> Config:
    return Config()  # type: ignore
