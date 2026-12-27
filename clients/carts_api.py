from typing import Any

import requests

from clients.base_api import BaseApi


class CartsApi(BaseApi):
    ADD = "/carts/add"

    def add(self, user_id: int, product_id: int, quantity: int) -> requests.Response:
        return self.add_payload(
            {"userId": user_id, "products": [{"id": product_id, "quantity": quantity}]}
        )

    def add_payload(self, payload: dict[str, Any]) -> requests.Response:
        """Sends the payload as it is, so a test can send an invalid one."""
        return self.post(self.ADD, body=payload)
