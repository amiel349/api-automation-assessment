import os

import pytest

from config.settings import DEFAULT_ENVIRONMENT

pytest_plugins = ["fixtures.api", "fixtures.data"]


def pytest_addoption(parser: pytest.Parser) -> None:
    """Adds --env. It wins over the ENV variable, and the default is local."""
    parser.addoption(
        "--env",
        default=os.environ.get("ENV", DEFAULT_ENVIRONMENT),
        help="environment to test: local, qa or stage (default: the ENV variable, then local)",
    )


def pytest_report_header(config: pytest.Config) -> str:
    return f"environment: {config.getoption('--env')}"
