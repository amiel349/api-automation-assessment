import requests

from clients.base_api import BaseApi


class ProductsApi(BaseApi):
    SEARCH = "/products/search"

    def search(self, text: str) -> requests.Response:
        return self.get(self.SEARCH, params={"q": text})
