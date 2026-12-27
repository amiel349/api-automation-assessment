import logging
import os

import pytest

from config.settings import DEFAULT_ENVIRONMENT

pytest_plugins = ["fixtures.api", "fixtures.data"]

logger = logging.getLogger("assertion")
MAX_VALUES_LENGTH = 200


def pytest_addoption(parser: pytest.Parser) -> None:
    """Adds --env. It wins over the ENV variable, and the default is local."""
    parser.addoption(
        "--env",
        default=os.environ.get("ENV", DEFAULT_ENVIRONMENT),
        help="environment to test: local, qa or stage (default: the ENV variable, then local)",
    )


def pytest_report_header(config: pytest.Config) -> str:
    return f"environment: {config.getoption('--env')}"


def pytest_assertion_pass(item: pytest.Item, lineno: int, orig: str, expl: str) -> None:
    """Logs every assertion that passed: the code, then the real values.

    pytest calls this hook by itself. A failed assertion is printed by pytest.
    """
    code = " ".join(orig.split())
    values = expl.splitlines()[0][:MAX_VALUES_LENGTH]
    logger.info("PASSED %s:%s assert %s  [%s]", item.path.name, lineno, code, values)
