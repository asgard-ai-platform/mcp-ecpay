"""Step 1: validate connection and credentials for QueryTradeInfo."""

from __future__ import annotations

import os
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from config.settings import BASE_URL, HASH_IV, HASH_KEY, MERCHANT_ID, PLATFORM_ID, get_url
from utils.checkmac import generate_checkmac


def check_env_vars() -> bool:
    print("Checking environment variables...")
    required = {
        "ECPAY_MERCHANT_ID": MERCHANT_ID,
        "ECPAY_HASH_KEY": HASH_KEY,
        "ECPAY_HASH_IV": HASH_IV,
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        print("  FAIL: Missing environment variables:")
        for name in missing:
            print(f"    - {name}")
        return False

    print("  OK: All required environment variables are set.")
    return True


def test_connection() -> bool:
    print(f"\nTesting connection to {BASE_URL}...")
    payload = {
        "MerchantID": MERCHANT_ID,
        "MerchantTradeNo": os.environ.get("ECPAY_TEST_MERCHANT_TRADE_NO", "T202604070001"),
        "TimeStamp": str(int(time.time())),
        "PlatformID": PLATFORM_ID,
    }
    payload["CheckMacValue"] = generate_checkmac(payload)

    try:
        response = requests.post(
            get_url("query_trade_info"),
            data=payload,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=15,
        )
    except requests.exceptions.ConnectionError:
        print(f"  FAIL: Cannot connect to {BASE_URL}")
        return False
    except requests.exceptions.Timeout:
        print("  FAIL: Connection timed out.")
        return False
    except Exception as exc:
        print(f"  FAIL: {exc}")
        return False

    print(f"  Status: {response.status_code}")
    text = (response.text or "").strip()
    if response.status_code == 200 and text:
        print(f"  OK: API reachable. Response: {text[:300]}")
        return True

    print(f"  FAIL: Unexpected status {response.status_code}: {text[:300]}")
    return False


def main() -> None:
    print("=" * 50)
    print("MCP Server — Connection Test")
    print("=" * 50)

    if not check_env_vars():
        raise SystemExit(1)

    ok = test_connection()
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
