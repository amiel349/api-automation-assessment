# Decisions

## 1. BaseApi, domains that inherit it, and one Dream client

**Decision.** `BaseApi` is the only class that sends HTTP. `AuthApi`, `ProductsApi` and `CartsApi` inherit it. `Dream` holds all of them.

**Why.** URL, timeout and logging live in one place. A test needs only one object: `dream.products.search(...)`. Inheritance is the simplest version: a domain calls `self.get(...)`.

**Trade-off.** Every domain also exposes `get`, `post`, `put` and `delete`, so a test could skip the domain methods. The alternative is composition: the domain receives an HTTP client and calls `self._http.get(...)`. It separates the two better, with a little more code.

## 2. Return the plain response and never raise on 4xx or 5xx

**Decision.** Client methods return `requests.Response`. The test checks the status.

**Why.** Positive and negative tests use the same methods. For a negative test, a 4xx is the expected result, not an exception.

**Trade-off.** Every test must check the status itself. It is one plain `assert`. Network errors and timeouts still raise.

## 3. Pydantic models that ignore unknown fields

**Decision.** Models in `models/` list only the fields we use. Unknown fields are ignored.

**Why.** Missing fields and wrong types fail clearly, and a new field in the API does not break the tests. Validation errors do not print the input, because it can hold tokens.

**Trade-off.** We do not notice new fields. Also, Pydantic converts some types by default, so the string `"5"` passes as an `int`.

## 4. A new client per test, one shared token

**Decision.** `get_dream` is function-scoped. `access_token` is session-scoped.

**Why.** Each test gets its own session, so a token from one test never reaches another. `get_dream` stays anonymous unless the test asks for `logged_in_dream` (directly or through `current_user`) or calls `use_token`. The `access_token` fixture logs in once per run, which keeps the run fast. The login tests and the purchase flow log in themselves, because login is part of what they check.

**Trade-off.** If the shared login fails, every test that needs the token fails. If a run lasted longer than the token, it would need a refresh. In one test, `get_dream` and `logged_in_dream` are the same object, so one test cannot use them as two different clients.

## 5. One end-to-end flow, and independent tests

**Decision.** One test covers the whole purchase flow. The other tests each check one behaviour and do not depend on each other or on the order.

**Why.** The flow proves that the parts work together. The small tests show which part is broken.

**Trade-off.** Some steps run more than once.

## 6. Settings in layers, secrets outside git

**Decision.** Environment file, then `.env`, then real environment variables. The later one wins. Credentials have no default. The environment is chosen with `--env`, then the `ENV` variable, then `local`.

**Why.** URLs are safe to commit and credentials are not. CI can set real variables without a file. `ENV` is easy to set in CI, and `--env` is listed in `pytest --help` and works the same in every shell. An unknown environment or a missing setting stops the run with a clear message.

**Trade-off.** There are two ways to choose the environment, and three places to look for a value. A `BASE_URL` in `.env` would override every environment. The three environment URLs are the same today, as the brief defines, so choosing another environment does not test another server yet.

## 7. Redaction and short tracebacks

**Decision.** Bodies pass through `utils/redaction.py` before they are logged or shown in a failure. pytest runs with `--tb=short`.

**Why.** `/auth/me` really returns the password and bank data, and login returns tokens. Longer pytest tracebacks can print function arguments, which include the password.

**Trade-off.** Redaction is a list of field names, so a new sensitive field must be added by hand. Fields such as email stay visible, and a body that is not JSON is not redacted. Short tracebacks show less detail. Running with `--tb=long` or `--showlocals` removes that protection.

## 8. Select the first product in stock

**Decision.** `selected_product` searches the live API and takes the first product with stock above zero.

**Why.** No hardcoded product id. It is not random, so while the API data stays the same, a rerun uses the same product and a failure can be reproduced.

**Trade-off.** We always test the same product. If the catalogue changes, the product can change too.

## 9. No automatic retries

**Decision.** A failed request or test is not retried.

**Why.** Retries can hide real failures.

**Trade-off.** A short network problem fails the run, and someone has to look at it.

## 10. Expected totals come from the search data

**Decision.** The product's total and discounted price in the cart are compared with values calculated from the price and discount that the search returned. The cart totals must then equal the totals of its only product. The calculation is in `utils/prices.py`, and the assertions are in the tests.

**Why.** The check compares two endpoints. Comparing the cart only with its own numbers would miss a wrong price.

**Trade-off.** The test repeats a small part of the business logic, and allows a difference of 0.5 in the discounted price because of the rounding below.

## 11. The client ignores cookies

**Decision.** `Dream` blocks all cookies on its session.

**Why.** Login returns the token in the body and also sets it as a cookie. With cookies kept, `/auth/me` passed even when `use_token` did nothing. Now only the `Authorization` header can authenticate a request.

**Trade-off.** Login through cookies is not tested.

## 12. Assertions live only in the tests

**Decision.** Tests use plain `assert`. `utils/`, `clients/` and `fixtures/` contain none. A fixture calls `raise_for_status()`, so a broken setup is an error and not a test failure.

**Why.** Reading a test shows everything it checks, without opening another file. The request log gives the URL and the body when an assert fails.

**Trade-off.** The cart checks are written twice, in `test_carts.py` and in the purchase flow.

## 13. Passed assertions are logged by a hook

**Decision.** `pytest_assertion_pass` in `conftest.py` logs each assertion that passed, with its line and real values.

**Why.** The tests keep plain `assert`, with no log line next to each one, and a new assertion is logged automatically. When a test fails, the log shows what was already correct.

**Trade-off.** The values are not redacted, only shortened. Tokens and passwords are safe while they stay `SecretStr` or are not asserted on.

# API behaviour we found

This is what the API does today. We do not claim that all of it is correct.

| Behaviour | Effect on the tests |
|---|---|
| Login with wrong credentials gives 400, not 401 | The tests expect 400 |
| `/carts/add` with an unknown product id gives 201 and an empty cart | Checking the status is not enough, so check the products too |
| `/carts/add` with an unknown user gives 404 | The test expects 404 |
| `/carts/add` is simulated. The new cart is not saved, and a GET with its id gives 404 | No follow-up GET and no cleanup |
| `/carts/add` rounds discounted totals to whole numbers, for each product and for the cart | The discounted price may differ by up to 0.5 from the exact value |
| `/auth/me` returns sensitive fields, such as the password and bank data | Bodies are redacted |
| Too many requests in a short time give 429 | Do not run several suites at the same time |
| `/carts/add` works without a token | The cart tests do not prove that login is required. In a real product I would report this |

# What I would add next

None of this exists yet.

- **CI:** run the checks and the tests on every pull request, with credentials from the CI secrets.
- **Reports:** a JUnit or HTML report, saved for each run.
- **Parallel runs:** `pytest-xdist`. Tests are independent, but each worker would log in once. The API limits requests (429), so use few workers.
- **Contract checks:** compare responses with an agreed schema, to notice new and changed fields.
