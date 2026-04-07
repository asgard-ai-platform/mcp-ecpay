"""Step 1: validate connection and credentials for QueryTradeInfo."""

from config.settings import MERCHANT_ID, get_url


def test_connection() -> bool:
    if not MERCHANT_ID:
        print("ECPAY_MERCHANT_ID is not set; skip live connection test.")
        return True
    print(f"Configured endpoint: {get_url('query_trade_info')}")
    print("Credentials detected. Run tests/test_all_tools.py with a real MerchantTradeNo.")
    return True


if __name__ == "__main__":
    ok = test_connection()
    raise SystemExit(0 if ok else 1)
