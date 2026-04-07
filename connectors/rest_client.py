"""HTTP connector for ECPay REST-form APIs."""

import time
from typing import Any

import requests

from auth.api_key import get_auth_headers
from config.settings import HTTP_TIMEOUT_SECONDS, RETRY_BACKOFF_SECONDS, RETRY_COUNT, get_url


def post_form(endpoint_key: str, payload: dict[str, Any]) -> dict[str, Any]:
    """POST x-www-form-urlencoded and parse key-value style response."""
    url = get_url(endpoint_key)
    headers = {"Content-Type": "application/x-www-form-urlencoded", **get_auth_headers()}

    retries = max(0, RETRY_COUNT)
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            response = requests.post(
                url,
                data=payload,
                headers=headers,
                timeout=HTTP_TIMEOUT_SECONDS,
            )
            if response.status_code in {403, 429} and attempt < retries:
                time.sleep(RETRY_BACKOFF_SECONDS * (attempt + 1))
                continue
            response.raise_for_status()
            return _parse_kv_response(response.text)
        except requests.RequestException as exc:
            last_error = exc
            if attempt >= retries:
                break
            time.sleep(RETRY_BACKOFF_SECONDS * (attempt + 1))

    raise RuntimeError(f"ECPay request failed after retries: {last_error}")


def _parse_kv_response(raw_text: str) -> dict[str, str]:
    data: dict[str, str] = {}
    for part in raw_text.split("&"):
        if "=" not in part:
            continue
        key, value = part.split("=", 1)
        data[key] = value
    return data
