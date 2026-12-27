import requests

from clients.base_api import BaseApi


class AuthApi(BaseApi):
    LOGIN = "/auth/login"
    CURRENT_USER = "/auth/me"

    def login(self, username: str, password: str) -> requests.Response:
        return self.post(self.LOGIN, body={"username": username, "password": password})

    def get_current_user(self) -> requests.Response:
        return self.get(self.CURRENT_USER)
