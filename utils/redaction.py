"""Hides sensitive values before anything is logged or shown in a failure."""

import json
from typing import Any

import requests

HIDDEN = "***"
SENSITIVE_KEYS = {
    "password",
    "accesstoken",
    "refreshtoken",
    "token",
    "bank",
    "crypto",
    "ssn",
    "ein",
}
MAX_BODY_LENGTH = 1500


def redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: HIDDEN if key.lower() in SENSITIVE_KEYS else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def readable_body(response: requests.Response) -> str:
    """The response body, redacted and shortened. Falls back to text when it is not JSON."""
    try:
        body = json.dumps(redact(response.json()))
    except requests.JSONDecodeError:
        body = response.text
    return body if len(body) <= MAX_BODY_LENGTH else f"{body[:MAX_BODY_LENGTH]}... (shortened)"
