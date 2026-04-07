from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./pokemon_tracker.db"
    justtcg_api_base: str = "https://api.justtcg.com"
    justtcg_api_key: str = ""
    allow_origins: str = "http://localhost:3000"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
