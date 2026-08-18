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

    # CHANGED: 1440 (24h) -> 30 minutes. Access tokens should be short-lived.
    access_token_expire_minutes: int = 30

    # NEW: Refresh tokens are long-lived and used to silently reissue access tokens.
    refresh_token_expire_days: int = 30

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

    # Phase 5.3 — brute-force protection
    login_fail_limit: int = 5
    login_fail_window_seconds: int = 900  # 15 min window to accumulate failures
    login_lockout_seconds: int = 900  # 15 min lock once limit is hit

    # 5.3.4 — plain IP throttles (no lockout escalation, just spam/abuse guard)
    register_limit: int = 5
    register_window_seconds: int = 3600  # 5 accounts/hour/IP
    refresh_limit: int = 30
    refresh_window_seconds: int = 900  # 30 refreshes/15min/IP — generous, legit clients refresh often
    admin_users_limit: int = 10
    admin_users_window_seconds: int = 3600  # 10 provisioned accounts/hour/IP

    # 5.3.5 — coarse global throttle (middleware, applies to ALL routes)
    global_rate_limit: int = 100
    global_rate_limit_window_seconds: int = 60  # 100 req/min/IP

    # 5.4.3 — upload hardening
    max_upload_size_bytes: int = 10 * 1024 * 1024  # 10 MB cap on evidence images

    # AI / CV thresholds
    blur_threshold: float = 80.0
    phash_hamming_threshold: int = 4
    cv_model_name: str = "mobilenet_v3_small"
    cv_num_classes: int = 9
    cv_model_version: str = "v1.0.0-pretrained"


settings = Settings()
