from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    litellm_base_url: str
    litellm_api_key: SecretStr
    tavily_api_key: SecretStr
    llm_model: str
    other_llm_models: list[str] = []
    image_model: str
    database_url: str = "sqlite:///inventory.db"
    cors_origins: list[str] = ["http://localhost:5173"]

    @property
    def selectable_models(self) -> list[str]:
        return [self.llm_model, *self.other_llm_models]


@lru_cache
def get_settings() -> Settings:
    return Settings()
