"""Calculates the prices a cart should have, from the product in the search."""

from models.products import Product


def total_price(product: Product, quantity: int) -> float:
    return round(product.price * quantity, 2)


def discounted_price(product: Product, quantity: int) -> float:
    """The exact price after the discount. The API rounds it to a whole number."""
    return total_price(product, quantity) * (1 - product.discount_percentage / 100)
