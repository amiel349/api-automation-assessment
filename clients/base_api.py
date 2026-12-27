"""The only place that sends HTTP requests."""

import logging
from typing import Any

import requests

from utils.redaction import readable_body, redact

logger = logging.getLogger("api")


class BaseApi:
    """GET, POST, PUT and DELETE with the base URL, a timeout and safe logging.

    Methods return the plain `requests.Response` and never raise on a 4xx or 5xx:
    the test decides which status is correct.
    """

    def __init__(self, session: requests.Session, base_url: str, timeout_seconds: float) -> None:
        self._session = session
        self._base_url = base_url.rstrip("/")
        self._timeout_seconds = timeout_seconds

    def get(self, path: str, params: dict[str, Any] | None = None) -> requests.Response:
        return self._send("GET", path, params=params)

    def post(self, path: str, body: Any = None) -> requests.Response:
        return self._send("POST", path, body=body)

    def put(self, path: str, body: Any = None) -> requests.Response:
        return self._send("PUT", path, body=body)

    def delete(self, path: str) -> requests.Response:
        return self._send("DELETE", path)

    def _send(
        self, method: str, path: str, params: dict[str, Any] | None = None, body: Any = None
    ) -> requests.Response:
        url = f"{self._base_url}{path}"
        logger.info("--> %s %s params=%s body=%s", method, url, params, redact(body))
        response = self._session.request(
            method, url, params=params, json=body, timeout=self._timeout_seconds
        )
        elapsed_ms = response.elapsed.total_seconds() * 1000
        logger.info(
            "<-- %s in %.0f ms %s", response.status_code, elapsed_ms, readable_body(response)
        )
        return response
