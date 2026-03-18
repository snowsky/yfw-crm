from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://crm:crm@localhost:5432/crm"
    secret_key:   str = "change-me-in-production"
    algorithm:    str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24 hours

    class Config:
        env_file = ".env"


settings = Settings()
