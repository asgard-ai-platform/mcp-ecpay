"""ECPay credential access helpers."""

from config.settings import HASH_IV, HASH_KEY, MERCHANT_ID


def get_auth_headers() -> dict[str, str]:
    """Validate required credentials and return transport headers."""
    if not MERCHANT_ID:
        raise RuntimeError("ECPAY_MERCHANT_ID is not set")
    if not HASH_KEY:
        raise RuntimeError("ECPAY_HASH_KEY is not set")
    if not HASH_IV:
        raise RuntimeError("ECPAY_HASH_IV is not set")
    # ECPay QueryTradeInfo uses form fields + CheckMacValue, not auth headers.
    return {}
