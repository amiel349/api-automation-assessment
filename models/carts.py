from pydantic import Field

from models.base import ApiModel


class CartProduct(ApiModel):
    id: int
    title: str
    price: float
    quantity: int
    total: float
    discount_percentage: float
    discounted_price: float


class Cart(ApiModel):
    id: int = Field(gt=0)
    user_id: int
    products: list[CartProduct]
    total: float
    discounted_total: float
    total_products: int
    total_quantity: int
