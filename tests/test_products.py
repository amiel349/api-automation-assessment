from http import HTTPStatus

import pytest

from clients.dream import Dream
from models.products import ProductSearchResponse
from utils.assertions import assert_status
from utils.data_loader import load_test_data

SEARCH = load_test_data("search.json")


def test_search_returns_products(get_dream: Dream) -> None:
    response = get_dream.products.search(SEARCH["matching_text"])

    assert_status(response, HTTPStatus.OK)
    search = ProductSearchResponse.model_validate(response.json())
    assert search.products, "The search returned no products"
    # "limit" is the number of products on this page; "total" counts all pages.
    assert len(search.products) == search.limit
    assert search.total >= len(search.products)


@pytest.mark.negative
def test_search_without_results_returns_an_empty_list(get_dream: Dream) -> None:
    response = get_dream.products.search(SEARCH["text_without_results"])

    assert_status(response, HTTPStatus.OK)
    search = ProductSearchResponse.model_validate(response.json())
    assert search.products == []
    assert search.total == 0
