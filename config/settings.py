"""Loads the settings of the environment chosen with the ENV variable."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

PROJECT_ROOT = Path(__file__).parent.parent
ENVIRONMENTS_DIR = Path(__file__).parent / "environments"
DEFAULT_ENVIRONMENT = "local"


@dataclass(frozen=True)
class Settings:
    environment: str
    base_url: str
    timeout_seconds: float
    username: str
    password: str = field(repr=False)


def load_settings() -> Settings:
    """Later sources win: environment file, then .env, then real environment variables."""
    environment = os.environ.get("ENV", DEFAULT_ENVIRONMENT)
    environment_file = ENVIRONMENTS_DIR / f"{environment}.env"
    if not environment_file.is_file():
        available = sorted(file.stem for file in ENVIRONMENTS_DIR.glob("*.env"))
        raise ValueError(f"Unknown ENV '{environment}'. Available: {', '.join(available)}")

    values = {
        **dotenv_values(environment_file),
        **dotenv_values(PROJECT_ROOT / ".env"),
        **os.environ,
    }
    return Settings(
        environment=environment,
        base_url=_required(values, "BASE_URL"),
        timeout_seconds=float(_required(values, "TIMEOUT_SECONDS")),
        username=_required(values, "API_USERNAME"),
        password=_required(values, "API_PASSWORD"),
    )


def _required(values: dict[str, str | None], name: str) -> str:
    value = values.get(name)
    if not value:
        raise ValueError(f"Missing setting '{name}'. See .env.example and config/environments/")
    return value
