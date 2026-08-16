from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # App
    app_env: str = "development"
    app_secret_key: str
    app_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440

    # PostgreSQL
    database_url: str

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_stream_name: str = "fasalrakshak:events"
    redis_consumer_group: str = "ai_workers"

    # MinIO
    minio_endpoint: str
    minio_access_key: str
    minio_secret_key: str
    minio_bucket_name: str = "fasalrakshak-evidence"
    minio_secure: bool = False
    minio_presigned_expiry_seconds: int = 3600

    # Open-Meteo
    open_meteo_base_url: str = "https://archive-api.open-meteo.com/v1/archive"

    # AI / CV thresholds
    blur_threshold: float = 80.0
    phash_hamming_threshold: int = 4
    cv_model_name: str = "mobilenet_v3_small"
    cv_num_classes: int = 9
    cv_model_version: str = "v1.0.0-pretrained"


settings = Settings()
