from models.products import Product, ProductSearchResponse


def first_product_in_stock(search: ProductSearchResponse) -> Product:
    in_stock = [product for product in search.products if product.stock > 0]
    assert in_stock, f"No product in stock among {len(search.products)} search results"
    return in_stock[0]
