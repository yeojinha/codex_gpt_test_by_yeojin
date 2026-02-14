from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Esports League Service"
    environment: str = "dev"
    secret_key: str = "change-me"
    access_token_expire_minutes: int = 60 * 24
    database_url: str = "postgresql+psycopg://postgres:postgres@db:5432/esports"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
