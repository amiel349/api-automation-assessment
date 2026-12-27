from http import HTTPStatus

import pytest

from clients.dream import Dream
from config.settings import Settings
from models.auth import LoginResponse, User
from utils.data_loader import load_test_data

INVALID_LOGINS = load_test_data("invalid_logins.json")


class TestAuth:
    def test_login_with_valid_credentials_returns_the_user_and_tokens(
        self, get_dream: Dream, settings: Settings
    ) -> None:
        response = get_dream.auth.login(settings.username, settings.password)

        assert response.status_code == HTTPStatus.OK
        # The model also checks that both tokens exist and are not empty.
        login = LoginResponse.model_validate(response.json())
        assert login.username == settings.username

    def test_current_user_is_the_user_who_logged_in(
        self, get_dream: Dream, settings: Settings
    ) -> None:
        login_response = get_dream.auth.login(settings.username, settings.password)
        assert login_response.status_code == HTTPStatus.OK
        login = LoginResponse.model_validate(login_response.json())

        get_dream.use_token(login.access_token.get_secret_value())
        response = get_dream.auth.get_current_user()

        assert response.status_code == HTTPStatus.OK
        user = User.model_validate(response.json())
        assert user.id == login.id
        assert user.username == login.username

    @pytest.mark.negative
    @pytest.mark.parametrize("invalid_login", INVALID_LOGINS, ids=lambda login: login["case"])
    def test_login_with_invalid_credentials_is_refused(
        self, get_dream: Dream, invalid_login: dict[str, str]
    ) -> None:
        response = get_dream.auth.login(invalid_login["username"], invalid_login["password"])

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json()["message"] == invalid_login["message"]

    @pytest.mark.negative
    def test_login_with_wrong_password_for_a_real_user_is_refused(
        self, get_dream: Dream, settings: Settings
    ) -> None:
        response = get_dream.auth.login(settings.username, f"{settings.password}-wrong")

        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert response.json()["message"] == "Invalid credentials"

    @pytest.mark.negative
    def test_current_user_without_token_is_unauthorized(self, get_dream: Dream) -> None:
        response = get_dream.auth.get_current_user()

        assert response.status_code == HTTPStatus.UNAUTHORIZED
        assert response.json()["message"] == "Access Token is required"

    @pytest.mark.negative
    def test_current_user_with_invalid_token_is_unauthorized(self, get_dream: Dream) -> None:
        get_dream.use_token("not-a-real-token")

        response = get_dream.auth.get_current_user()

        assert response.status_code == HTTPStatus.UNAUTHORIZED
        assert response.json()["message"] == "Invalid/Expired Token!"
