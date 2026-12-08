from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="MATCH_", env_file=".env", extra="ignore")
    database_url: str = "sqlite:///./data/matchdiscovery.db"
    model_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai/"
    model_name: str = ""
    model_api_key: SecretStr = SecretStr("")

    web_search_model: str = ""

    search_provider: str = "independent"
