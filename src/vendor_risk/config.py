"""Configuration — assessor provider + risk scoring policy."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="VRISK_", env_file=".env", extra="ignore")

    # Control assessor: "rules" (default, deterministic offline), "openai", "anthropic".
    assessor: str = "rules"
    model: str = "rules-small"

    # Risk score above which a vendor needs human review even without a high/critical gap.
    review_score_threshold: int = 20


_CACHE: dict[str, Settings] = {}


def get_settings(name: str = "default") -> Settings:
    if name not in _CACHE:
        _CACHE[name] = Settings()
    return _CACHE[name]


def reset_settings(name: str = "default") -> None:
    _CACHE.pop(name, None)
