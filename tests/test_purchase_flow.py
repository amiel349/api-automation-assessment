from http import HTTPStatus

import pytest

from clients.dream import Dream
from config.settings import Settings
from models.auth import LoginResponse, User
from models.carts import Cart
from models.products import ProductSearchResponse
from utils.data_loader import load_test_data
from utils.prices import discounted_price, total_price
from utils.products import first_product_in_stock


class TestPurchaseFlow:
    @pytest.mark.smoke
    def test_user_can_search_and_add_product_to_cart(
        self, get_dream: Dream, settings: Settings
    ) -> None:
        search_text = load_test_data("search.json")["matching_text"]
        quantity = 2

        # 1. Log in and validate the response
        login_response = get_dream.auth.login(settings.username, settings.password)
        assert login_response.status_code == HTTPStatus.OK, (
            f"status is {login_response.status_code}"
        )
        login = LoginResponse.model_validate(login_response.json())
        assert login.username == settings.username, f"username is {login.username}"

        # 2. Extract the token and send it with every next request
        token = login.access_token.get_secret_value()
        get_dream.use_token(token)

        # 3. Get the current user and extract the id
        user_response = get_dream.auth.get_current_user()
        assert user_response.status_code == HTTPStatus.OK, f"status is {user_response.status_code}"
        user_id = User.model_validate(user_response.json()).id
        assert user_id == login.id, f"user id is {user_id}"

        # 4. Search for a phone
        search_response = get_dream.products.search(search_text)
        assert search_response.status_code == HTTPStatus.OK, (
            f"status is {search_response.status_code}"
        )
        search = ProductSearchResponse.model_validate(search_response.json())

        # 5. Select the first product in stock
        product = first_product_in_stock(search)

        # 6. Add the product to the user's cart
        cart_response = get_dream.carts.add(user_id, product.id, quantity)
        assert cart_response.status_code == HTTPStatus.CREATED, (
            f"status is {cart_response.status_code}"
        )

        # 7. Validate the cart: user, product, quantity and totals
        cart = Cart.model_validate(cart_response.json())
        assert cart.user_id == user_id, f"cart user id is {cart.user_id}"

        assert len(cart.products) == 1, f"cart has {len(cart.products)} products"
        cart_product = cart.products[0]
        assert cart_product.id == product.id, f"product id is {cart_product.id}"
        assert cart_product.title == product.title, f"product title is {cart_product.title}"
        assert cart_product.price == product.price, f"product price is {cart_product.price}"
        assert cart_product.quantity == quantity, f"product quantity is {cart_product.quantity}"

        # Expected prices come from the search.
        # The API rounds the discounted price, so 0.5 is allowed.
        assert cart_product.total == pytest.approx(total_price(product, quantity)), (
            f"product total is {cart_product.total}"
        )
        assert cart_product.discounted_price == pytest.approx(
            discounted_price(product, quantity), abs=0.5
        ), f"discounted price is {cart_product.discounted_price}"

        # The cart has one product, so the cart totals are the totals of that product.
        assert cart.total == pytest.approx(cart_product.total), f"cart total is {cart.total}"
        assert cart.discounted_total == pytest.approx(cart_product.discounted_price), (
            f"cart discounted total is {cart.discounted_total}"
        )
        assert cart.total_products == 1, f"cart total products is {cart.total_products}"
        assert cart.total_quantity == quantity, f"cart total quantity is {cart.total_quantity}"
