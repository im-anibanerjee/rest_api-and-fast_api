from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """ every value that changes between laptop, tests and a server, read from the environment or .env """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost/shared_wallet"
    # only for your laptop; a real server sets SECRET_KEY to a long random value (python -c "import secrets; print(secrets.token_hex(32))")
    secret_key: str = "dev-only-secret-key-change-me-before-deploying"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    # the react dev server's address; a list in the environment is written as json: ["http://a","http://b"]
    cors_origins: list[str] = ["http://localhost:5173"]
    testing: bool = False
    run_scheduler: bool = True
    scheduler_interval_seconds: int = 3600
    max_import_bytes: int = 1_000_000
    max_import_rows: int = 1000
    notification_keep_days: int = 90


settings = Settings()
