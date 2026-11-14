from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str = "postgresql+psycopg://resgata:resgata@localhost:5432/resgata"
    APP_NAME: str = "RESGATA API"


settings = Settings()
