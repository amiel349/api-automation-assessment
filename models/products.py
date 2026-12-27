from pydantic import Field

from models.base import ApiModel


class Product(ApiModel):
    id: int = Field(gt=0)
    title: str
    price: float = Field(ge=0)
    discount_percentage: float = Field(ge=0, le=100)
    stock: int = Field(ge=0)


class ProductSearchResponse(ApiModel):
    products: list[Product]
    total: int = Field(ge=0)
    skip: int = Field(ge=0)
    limit: int = Field(ge=0)
