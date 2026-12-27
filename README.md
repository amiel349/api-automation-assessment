# API automation assessment

API tests for [DummyJSON](https://dummyjson.com), written in Python with pytest, requests and Pydantic.
They cover login, product search and carts.

- Decisions, trade-offs and API behaviour we found: [docs/DECISIONS.md](docs/DECISIONS.md)
- Rules for adding tests: [.claude/skills/api-tests/SKILL.md](.claude/skills/api-tests/SKILL.md)

## Setup

You need Python 3.12 or newer and [uv](https://docs.astral.sh/uv/).

```sh
uv sync
cp .env.example .env
```

Then open `.env` and fill in `API_USERNAME` and `API_PASSWORD` with the credentials from the assessment brief.
Git ignores `.env`. Do not commit it.

## Run

```sh
uv run pytest                # local, the default
uv run pytest --env=local
uv run pytest --env=qa
uv run pytest --env=stage
```

The `ENV` variable does the same, which is useful in CI:

```sh
ENV=qa uv run pytest
```

If both are given, `--env` wins. The first lines of the output show the environment in use.

Run only some of the tests:

```sh
uv run pytest --env=qa -m smoke       # the main purchase flow
uv run pytest --env=qa -m negative    # cases the API must refuse or answer with nothing
uv run pytest --env=qa tests/test_carts.py   # one file
uv run pytest --env=qa tests/test_carts.py::TestCarts   # one class
uv run pytest --env=qa tests/test_carts.py::TestCarts::test_add_product_to_cart   # one test
```

In an activated venv (`source .venv/bin/activate`), `pytest --env=qa` and `ENV=qa pytest` work too.

Code checks:

```sh
uv run ruff check .
uv run ruff format --check .
uv run mypy .
```

## Structure

```text
clients/              BaseApi (HTTP), one class per domain, and Dream, which holds them all
config/               settings.py, and environments/ with one .env file per environment (no secrets)
fixtures/             pytest fixtures: clients and token (api.py), user and product (data.py)
models/               Pydantic models of the responses
test_data/            JSON inputs for the tests
tests/                one test class per file, with all the assertions
utils/                test data loading, product selection, expected prices, redaction (no assertions)
docs/                 decisions
.claude/skills/       instructions for AI agents that work on this project
conftest.py           registers the fixture files and the --env option, logs passed assertions
pyproject.toml        dependencies, and pytest, ruff and mypy settings
```

## How a request travels

```text
test -> Dream -> domain -> BaseApi -> API
```

For example, `get_dream.products.search("phone")`:

1. The test gets a `Dream` client from the `get_dream` fixture.
2. `Dream` holds the domains: `auth`, `products` and `carts`. They share one `requests.Session`.
3. `ProductsApi.search` knows the path and the parameters, and calls `self.get(...)`.
4. `BaseApi` adds the base URL and the timeout, sends the request and logs it.
5. The plain `requests.Response` comes back. The test checks the status, then parses the body with a model.

The main fixtures:

| Fixture | Gives |
|---|---|
| `get_dream` | A new client for each test, not logged in |
| `logged_in_dream` | The same client as `get_dream`, after it received the token |
| `current_user` | The logged-in user, from `/auth/me` |
| `selected_product` | The first product in stock, from a live search |

In one test, `get_dream` and `logged_in_dream` are the same object.
A test that needs a client without a token must not use `logged_in_dream` or `current_user`.

## Environments

`--env`, or the `ENV` variable, chooses a file in `config/environments/`: `local` (default), `qa` or `stage`.
An unknown name fails with the list of available ones.
All three point to the same URL today.

If a setting is in more than one place, the later one wins:

1. `config/environments/<environment>.env`
2. `.env`
3. real environment variables

`ENV` itself must be a real environment variable. It is not read from `.env`.
A missing setting fails with its name.

## When a test fails

Every check is a plain `assert` in the test, so pytest shows the line that failed with the actual and expected values.
Below it, pytest prints the log of every request in that test: method, URL, body, status and response body.
The log also has every assertion that passed before the failure, with its real values.
To see the log of passing tests too, add `--log-cli-level=INFO`:

```sh
uv run pytest --env=qa -m smoke --log-cli-level=INFO
```

If the assertion lines are missing after an update, delete `tests/__pycache__` and run again.

If the setup fails, for example the shared login, the test is reported as an error and not as a failure.

Passwords, tokens, and bank, crypto, SSN and EIN fields are shown as `***`. Long bodies are shortened.
The hidden field names are in `SENSITIVE_KEYS` in `utils/redaction.py`.
Other personal fields, such as email, are not hidden.

## How to extend

**Add an endpoint.** Add the path as a class member of the domain in `clients/`, and a method that uses it and returns `requests.Response`:

```python
BY_ID = "/products/{product_id}"


def get_by_id(self, product_id: int) -> requests.Response:
    return self.get(self.BY_ID.format(product_id=product_id))
```

If the response has a new shape, add a model in `models/`.

**Add a domain.** Create a class in `clients/` that inherits `BaseApi`, then add one line to `Dream.__init__`:

```python
self.users = UsersApi(*connection)
```

**Add an environment.** Create `config/environments/<name>.env` with `BASE_URL` and `TIMEOUT_SECONDS`, then run with `--env=<name>`. No code change is needed.
