"""ECPay CheckMacValue generation and verification."""

from __future__ import annotations

import hashlib
from urllib.parse import quote_plus

from config.settings import HASH_IV, HASH_KEY

_ENCODE_REPLACEMENTS = {
    "%2d": "-",
    "%5f": "_",
    "%2e": ".",
    "%21": "!",
    "%2a": "*",
    "%28": "(",
    "%29": ")",
}


def generate_checkmac(params: dict[str, str]) -> str:
    if not HASH_KEY or not HASH_IV:
        raise RuntimeError("ECPAY_HASH_KEY and ECPAY_HASH_IV are required")

    filtered = {k: str(v) for k, v in params.items() if k != "CheckMacValue" and v is not None}
    sorted_pairs = sorted(filtered.items(), key=lambda item: item[0].lower())
    joined = "&".join(f"{key}={value}" for key, value in sorted_pairs)
    source = f"HashKey={HASH_KEY}&{joined}&HashIV={HASH_IV}"

    encoded = quote_plus(source, safe="").lower()
    for before, after in _ENCODE_REPLACEMENTS.items():
        encoded = encoded.replace(before, after)

    digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest().upper()
    return digest


def verify_checkmac(response_params: dict[str, str]) -> bool:
    expected = response_params.get("CheckMacValue", "")
    if not expected:
        return False
    actual = generate_checkmac(response_params)
    return actual == expected.upper()
