from http.cookiejar import DefaultCookiePolicy

import requests

from clients.auth_api import AuthApi
from clients.carts_api import CartsApi
from clients.products_api import ProductsApi
from config.settings import Settings


class Dream:
    """The API client: one object that holds every domain.

    All domains share one session, so a token set here is sent by all of them.
    """

    def __init__(self, settings: Settings) -> None:
        self._session = requests.Session()
        # Login also sets cookies. Without this, /auth/me would pass even with no token header.
        self._session.cookies.set_policy(DefaultCookiePolicy(allowed_domains=[]))
        connection = (self._session, settings.base_url, settings.timeout_seconds)
        self.auth = AuthApi(*connection)
        self.products = ProductsApi(*connection)
        self.carts = CartsApi(*connection)

    def use_token(self, access_token: str) -> None:
        """Every request after this one is authenticated."""
        self._session.headers["Authorization"] = f"Bearer {access_token}"

    def close(self) -> None:
        self._session.close()
