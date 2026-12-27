from http import HTTPStatus

import pytest

from clients.dream import Dream
from config.settings import Settings
from models.auth import LoginResponse, User
from models.carts import Cart
from models.products import ProductSearchResponse
from utils.assertions import assert_status
from utils.cart_assertions import assert_cart_contains
from utils.data_loader import load_test_data
from utils.products import first_product_in_stock


@pytest.mark.smoke
def test_user_can_search_and_add_product_to_cart(get_dream: Dream, settings: Settings) -> None:
    search_text = load_test_data("search.json")["matching_text"]
    quantity = 2

    # 1. Log in and validate the response
    login_response = get_dream.auth.login(settings.username, settings.password)
    assert_status(login_response, HTTPStatus.OK)
    login = LoginResponse.model_validate(login_response.json())
    assert login.username == settings.username

    # 2. Extract the token and send it with every next request
    token = login.access_token.get_secret_value()
    get_dream.use_token(token)

    # 3. Get the current user and extract the id
    user_response = get_dream.auth.get_current_user()
    assert_status(user_response, HTTPStatus.OK)
    user_id = User.model_validate(user_response.json()).id
    assert user_id == login.id

    # 4. Search for a phone
    search_response = get_dream.products.search(search_text)
    assert_status(search_response, HTTPStatus.OK)
    search = ProductSearchResponse.model_validate(search_response.json())

    # 5. Select the first product in stock
    product = first_product_in_stock(search)

    # 6. Add the product to the user's cart
    cart_response = get_dream.carts.add(user_id, product.id, quantity)
    assert_status(cart_response, HTTPStatus.CREATED)

    # 7. Validate the cart: user, product, quantity and totals
    cart = Cart.model_validate(cart_response.json())
    assert cart.user_id == user_id
    assert_cart_contains(cart, product, quantity)
