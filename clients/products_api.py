import requests

from clients.base_api import BaseApi


class ProductsApi(BaseApi):
    def search(self, text: str) -> requests.Response:
        return self.get("/products/search", params={"q": text})
