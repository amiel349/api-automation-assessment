from typing import Any

import pytest

from models.carts import Cart
from models.products import Product


def assert_cart_contains(cart: Cart, product: Product, quantity: int) -> None:
    """The cart holds the product with this quantity, and all the totals are correct.

    Expected values come from the product in the search, not from the cart itself.
    """
    __tracebackhide__ = True
    lines = [line for line in cart.products if line.id == product.id]
    assert len(lines) == 1, (
        f"expected product {product.id} ({product.title}) once in the cart\n"
        f"actual product ids: {[line.id for line in cart.products]}"
    )
    line = lines[0]

    expected_total = round(product.price * quantity, 2)
    expected_discounted = expected_total * (1 - product.discount_percentage / 100)

    _assert_equal("product title", line.title, product.title)
    _assert_equal("product price", line.price, pytest.approx(product.price))
    _assert_equal("product quantity", line.quantity, quantity)
    _assert_equal("product total", line.total, pytest.approx(expected_total))
    # The API rounds this price to a whole number, so it can differ by up to 0.5.
    _assert_equal(
        "discounted price", line.discounted_price, pytest.approx(expected_discounted, abs=0.5)
    )

    # The cart totals are the sums of its lines.
    lines_total = sum(line.total for line in cart.products)
    lines_discounted = sum(line.discounted_price for line in cart.products)
    lines_quantity = sum(line.quantity for line in cart.products)
    _assert_equal("cart total", cart.total, pytest.approx(lines_total))
    _assert_equal("cart discounted total", cart.discounted_total, pytest.approx(lines_discounted))
    _assert_equal("cart total products", cart.total_products, len(cart.products))
    _assert_equal("cart total quantity", cart.total_quantity, lines_quantity)


def _assert_equal(name: str, actual: Any, expected: Any) -> None:
    __tracebackhide__ = True
    assert actual == expected, f"{name}: expected {expected}, actual {actual}"
