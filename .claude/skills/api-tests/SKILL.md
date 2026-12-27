---
name: api-tests
description: How to write API tests and extend the framework in this project. Use when adding or changing tests, API domains or endpoints, models, fixtures or test data.
---

# API tests

A request travels `test -> Dream -> domain -> BaseApi -> API`. Keep each part in its place:

- `clients/`: paths and parameters. Methods return `requests.Response` and never check it.
- `models/`: response shapes. Models inherit `ApiModel`, with snake_case names for the API's camelCase.
- `fixtures/`: setup and cleanup. A new fixture file must be added to `conftest.py`.
- `test_data/`: JSON inputs, read with `load_test_data("<file>.json")`.
- `utils/`: data loading, calculations and redaction. No assertions.
- `tests/`: the scenario and all its assertions.

## Rules

1. Send requests only through a `Dream` client.
2. Write plain `assert` statements in the test, each with a short message that shows the actual value: `assert response.status_code == HTTPStatus.OK, f"status is {response.status_code}"`. Never put a token, a password or a whole body in a message. Check `response.status_code` first, then parse the body with a model. For a refused request, also check `response.json()["message"]`. In a fixture, call `response.raise_for_status()`.
3. Each test must pass alone and in any order.
4. Take the user and the product from `current_user` and `selected_product`.
5. Use `get_dream` for anonymous requests and `logged_in_dream` for authenticated ones. In one test they are the same object, so a test without a token must not use `logged_in_dream` or `current_user`.
6. Mark only with the markers in `pyproject.toml`: `smoke` and `negative`.
7. Add type hints everywhere. mypy runs in strict mode.
8. Keep the code simple enough to explain in one minute.

Read "API behaviour we found" in `docs/DECISIONS.md` before you choose an expected status.

## Add an endpoint and a test

1. Call the endpoint once and look at the real status and body.
2. Add the path as a class member of the domain in `clients/`, and a method that uses it. For a new domain, inherit `BaseApi` and add the class to `Dream.__init__`.
3. Add a model in `models/` if the response has a new shape. Include only the fields you check.
4. If the response has a new sensitive field, add its name in lowercase to `SENSITIVE_KEYS` in `utils/redaction.py`.
5. Put inputs in `test_data/` if they are shared or used to parametrize.
6. Write the test inside the class of its domain file: `Test<Domain>` in `tests/test_<domain>.py`. One class per file, and no shared state on `self`.
7. Run the commands below.

## Example

```python
from http import HTTPStatus

from clients.dream import Dream
from models.auth import User
from models.carts import Cart
from models.products import Product


class TestCarts:
    def test_add_product_to_cart(
        self, logged_in_dream: Dream, current_user: User, selected_product: Product
    ) -> None:
        response = logged_in_dream.carts.add(current_user.id, selected_product.id, quantity=2)

        assert response.status_code == HTTPStatus.CREATED, f"status is {response.status_code}"
        cart = Cart.model_validate(response.json())
        assert cart.user_id == current_user.id
        assert cart.products[0].id == selected_product.id
        assert cart.products[0].quantity == 2
```

## Do not

- Put an `assert` or an assertion helper outside `tests/`.
- Call `requests` or write a URL in a test.
- Write a path inside a domain method. Paths are class members.
- Hardcode the id of a real user or product.
- Put credentials or tokens in code, test data or `config/environments/`. Do not read or print `.env`.
- Use `try`/`except` in a test. Cleanup belongs in a fixture, after `yield`.
- Log or print a body without `redact` or `readable_body`.
- Add retries or `sleep` to make a test pass.

## Before you finish

```sh
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy .
```
