from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    CLICKHOUSE_HOST: str = "localhost"
    CLICKHOUSE_PORT: int = 8123
    CLICKHOUSE_USER: str = "default"
    CLICKHOUSE_PASSWORD: str = ""
    CLICKHOUSE_DB: str = "default"
    
    BATCH_SIZE: int = 100
    FLUSH_INTERVAL_SECONDS: int = 5
    SOURCE_TYPE: str = "mock"  # mock, sqs, kafka, etc.
    USE_MOCK_DB: bool = False

    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()
