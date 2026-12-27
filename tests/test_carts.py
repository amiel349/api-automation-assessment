from http import HTTPStatus
from typing import Any

import pytest

from clients.dream import Dream
from models.auth import User
from models.carts import Cart
from models.products import Product
from utils.data_loader import load_test_data
from utils.prices import discounted_price, total_price

INVALID_CARTS = load_test_data("invalid_carts.json")
QUANTITY = 2


def case_name(case: dict[str, Any]) -> str:
    return str(case["name"])


class TestCarts:
    def test_add_product_to_cart(
        self, logged_in_dream: Dream, current_user: User, selected_product: Product
    ) -> None:
        response = logged_in_dream.carts.add(current_user.id, selected_product.id, QUANTITY)

        assert response.status_code == HTTPStatus.CREATED, f"status is {response.status_code}"
        cart = Cart.model_validate(response.json())
        assert cart.user_id == current_user.id, f"cart user id is {cart.user_id}"

        assert len(cart.products) == 1, f"cart has {len(cart.products)} products"
        cart_product = cart.products[0]
        assert cart_product.id == selected_product.id, f"product id is {cart_product.id}"
        assert cart_product.title == selected_product.title, (
            f"product title is {cart_product.title}"
        )
        assert cart_product.price == selected_product.price, (
            f"product price is {cart_product.price}"
        )
        assert cart_product.quantity == QUANTITY, f"product quantity is {cart_product.quantity}"

        # Expected prices come from the search.
        # The API rounds the discounted price, so 0.5 is allowed.
        assert cart_product.total == pytest.approx(total_price(selected_product, QUANTITY)), (
            f"product total is {cart_product.total}"
        )
        assert cart_product.discounted_price == pytest.approx(
            discounted_price(selected_product, QUANTITY), abs=0.5
        ), f"discounted price is {cart_product.discounted_price}"

        # The cart has one product, so the cart totals are the totals of that product.
        assert cart.total == pytest.approx(cart_product.total), f"cart total is {cart.total}"
        assert cart.discounted_total == pytest.approx(cart_product.discounted_price), (
            f"cart discounted total is {cart.discounted_total}"
        )
        assert cart.total_products == 1, f"cart total products is {cart.total_products}"
        assert cart.total_quantity == QUANTITY, f"cart total quantity is {cart.total_quantity}"

    @pytest.mark.negative
    @pytest.mark.parametrize("case", INVALID_CARTS["invalid_users"], ids=case_name)
    def test_add_cart_with_invalid_user_is_refused(
        self, logged_in_dream: Dream, selected_product: Product, case: dict[str, Any]
    ) -> None:
        # The product is valid, so only the user can be the reason for the error.
        products = [{"id": selected_product.id, "quantity": QUANTITY}]

        response = logged_in_dream.carts.add_payload({**case["user"], "products": products})

        assert response.status_code == HTTPStatus(case["status"]), (
            f"status is {response.status_code}"
        )
        assert response.json()["message"] == case["message"], (
            f"message is {response.json()['message']}"
        )

    @pytest.mark.negative
    @pytest.mark.parametrize("case", INVALID_CARTS["invalid_products"], ids=case_name)
    def test_add_cart_without_products_is_refused(
        self, logged_in_dream: Dream, current_user: User, case: dict[str, Any]
    ) -> None:
        # The user is valid, so only the products can be the reason for the error.
        response = logged_in_dream.carts.add_payload(
            {"userId": current_user.id, **case["products"]}
        )

        assert response.status_code == HTTPStatus(case["status"]), (
            f"status is {response.status_code}"
        )
        assert response.json()["message"] == case["message"], (
            f"message is {response.json()['message']}"
        )

    @pytest.mark.negative
    def test_add_unknown_product_creates_empty_cart(
        self, logged_in_dream: Dream, current_user: User
    ) -> None:
        unknown_product_id = INVALID_CARTS["unknown_product_id"]

        response = logged_in_dream.carts.add(current_user.id, unknown_product_id, QUANTITY)

        # Surprising: an error would be expected, but today the API ignores the unknown product.
        assert response.status_code == HTTPStatus.CREATED, f"status is {response.status_code}"
        cart = Cart.model_validate(response.json())
        assert cart.products == [], f"cart has {len(cart.products)} products"
        assert cart.total == 0, f"cart total is {cart.total}"
        assert cart.discounted_total == 0, f"cart discounted total is {cart.discounted_total}"
        assert cart.total_products == 0, f"cart total products is {cart.total_products}"
        assert cart.total_quantity == 0, f"cart total quantity is {cart.total_quantity}"
