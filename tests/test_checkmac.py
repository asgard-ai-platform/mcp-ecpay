import hashlib
import os
import sys
from urllib.parse import quote_plus

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils import checkmac


def _expected_digest(hash_key: str, hash_iv: str, payload: dict[str, str]) -> str:
    filtered = {k: v for k, v in payload.items() if k != "CheckMacValue"}
    sorted_pairs = sorted(filtered.items(), key=lambda item: item[0].lower())
    joined = "&".join(f"{k}={v}" for k, v in sorted_pairs)
    source = f"HashKey={hash_key}&{joined}&HashIV={hash_iv}"
    encoded = quote_plus(source, safe="").lower()
    for before, after in {
        "%2d": "-",
        "%5f": "_",
        "%2e": ".",
        "%21": "!",
        "%2a": "*",
        "%28": "(",
        "%29": ")",
    }.items():
        encoded = encoded.replace(before, after)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest().upper()


def test_generate_checkmac_and_verify(monkeypatch):
    monkeypatch.setattr(checkmac, "HASH_KEY", "HashKey123")
    monkeypatch.setattr(checkmac, "HASH_IV", "HashIV456")

    payload = {
        "MerchantID": "3002607",
        "MerchantTradeNo": "T202604070001",
        "TimeStamp": "1712476800",
        "PlatformID": "",
    }
    actual = checkmac.generate_checkmac(payload)
    expected = _expected_digest("HashKey123", "HashIV456", payload)
    assert actual == expected

    response = dict(payload)
    response["TradeNo"] = "2404070000000001"
    response["CheckMacValue"] = checkmac.generate_checkmac(response)
    assert checkmac.verify_checkmac(response) is True


def test_verify_checkmac_false_when_missing():
    assert checkmac.verify_checkmac({"MerchantID": "x"}) is False
