"""Assertions that explain a failure without a rerun."""

from http import HTTPStatus

import requests

from utils.redaction import readable_body


def assert_status(response: requests.Response, expected: HTTPStatus) -> None:
    __tracebackhide__ = True
    assert response.status_code == expected, (
        f"{response.request.method} {response.url}\n"
        f"expected status: {expected.value} {expected.phrase}\n"
        f"actual status:   {response.status_code} {response.reason}\n"
        f"response body:   {readable_body(response)}"
    )


def assert_error(response: requests.Response, expected: HTTPStatus, message: str) -> None:
    """The API refused the request with this status and this message."""
    __tracebackhide__ = True
    assert_status(response, expected)
    actual = response.json().get("message")
    assert actual == message, (
        f"{response.request.method} {response.url}\n"
        f"expected message: {message!r}\n"
        f"actual message:   {actual!r}"
    )
