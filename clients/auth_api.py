import requests

from clients.base_api import BaseApi


class AuthApi(BaseApi):
    def login(self, username: str, password: str) -> requests.Response:
        return self.post("/auth/login", body={"username": username, "password": password})

    def get_current_user(self) -> requests.Response:
        return self.get("/auth/me")
