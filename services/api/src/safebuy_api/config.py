from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SAFEBUY_", env_file=".env", extra="ignore")

    environment: Literal["local", "test", "staging"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    # URLs carry credentials, so they are secrets and never appear in logs or reprs.
    database_url: SecretStr
    redis_url: SecretStr
    # Only the fake provider exists. Real money is out of scope: see docs/adr/0003.
    payment_provider: Literal["fake"] = "fake"


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # values come from the environment
