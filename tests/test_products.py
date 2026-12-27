from http import HTTPStatus

import pytest

from clients.dream import Dream
from models.products import ProductSearchResponse
from utils.data_loader import load_test_data

SEARCH = load_test_data("search.json")


class TestProducts:
    def test_search_returns_products(self, get_dream: Dream) -> None:
        response = get_dream.products.search(SEARCH["matching_text"])

        assert response.status_code == HTTPStatus.OK, f"status is {response.status_code}"
        search = ProductSearchResponse.model_validate(response.json())
        assert search.products, "The search returned no products"
        # "limit" is the number of products on this page; "total" counts all pages.
        assert len(search.products) == search.limit, (
            f"got {len(search.products)} products, limit is {search.limit}"
        )
        assert search.total >= len(search.products), f"total is {search.total}"

    @pytest.mark.negative
    def test_search_without_results_returns_an_empty_list(self, get_dream: Dream) -> None:
        response = get_dream.products.search(SEARCH["text_without_results"])

        assert response.status_code == HTTPStatus.OK, f"status is {response.status_code}"
        search = ProductSearchResponse.model_validate(response.json())
        assert search.products == [], f"got {len(search.products)} products"
        assert search.total == 0, f"total is {search.total}"
