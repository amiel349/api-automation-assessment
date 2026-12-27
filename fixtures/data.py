from http import HTTPStatus

import pytest

from clients.dream import Dream
from models.auth import User
from models.products import Product, ProductSearchResponse
from utils.assertions import assert_status
from utils.data_loader import load_test_data
from utils.products import first_product_in_stock


@pytest.fixture
def current_user(logged_in_dream: Dream) -> User:
    response = logged_in_dream.auth.get_current_user()
    assert_status(response, HTTPStatus.OK)
    return User.model_validate(response.json())


@pytest.fixture
def selected_product(get_dream: Dream) -> Product:
    """A real product, picked from a live search."""
    response = get_dream.products.search(load_test_data("search.json")["matching_text"])
    assert_status(response, HTTPStatus.OK)
    return first_product_in_stock(ProductSearchResponse.model_validate(response.json()))
