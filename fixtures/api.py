from collections.abc import Iterator
from http import HTTPStatus

import pytest

from clients.dream import Dream
from config.settings import Settings, load_settings
from models.auth import LoginResponse
from utils.assertions import assert_status


@pytest.fixture(scope="session")
def settings(request: pytest.FixtureRequest) -> Settings:
    return load_settings(request.config.getoption("--env"))


@pytest.fixture
def get_dream(settings: Settings) -> Iterator[Dream]:
    """A new client for each test, not logged in."""
    dream = Dream(settings)
    yield dream
    dream.close()


@pytest.fixture(scope="session")
def access_token(settings: Settings) -> Iterator[str]:
    """Logs in once per run; the token is only read after that."""
    dream = Dream(settings)
    response = dream.auth.login(settings.username, settings.password)
    assert_status(response, HTTPStatus.OK)
    yield LoginResponse.model_validate(response.json()).access_token.get_secret_value()
    dream.close()


@pytest.fixture
def logged_in_dream(get_dream: Dream, access_token: str) -> Dream:
    """The same client as get_dream, after it received the token."""
    get_dream.use_token(access_token)
    return get_dream
