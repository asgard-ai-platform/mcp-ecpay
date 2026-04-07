"""ECPay trade query tools."""

from __future__ import annotations

import time

from app import mcp
from config.settings import MERCHANT_ID, PLATFORM_ID
from connectors.rest_client import post_form
from utils.checkmac import generate_checkmac, verify_checkmac


@mcp.tool()
def query_trade_info(
    merchant_trade_no: str,
    timestamp: int | None = None,
    platform_id: str | None = None,
    verify_response_checkmac: bool = True,
) -> dict:
    """Query ECPay order status by MerchantTradeNo."""
    if not MERCHANT_ID:
        raise RuntimeError("ECPAY_MERCHANT_ID is not set")
    if not merchant_trade_no:
        raise ValueError("merchant_trade_no is required")

    ts = int(timestamp or time.time())
    payload = {
        "MerchantID": MERCHANT_ID,
        "MerchantTradeNo": merchant_trade_no,
        "TimeStamp": str(ts),
        "PlatformID": platform_id if platform_id is not None else PLATFORM_ID,
    }
    payload["CheckMacValue"] = generate_checkmac(payload)

    response = post_form("query_trade_info", payload)

    verification: dict[str, bool | str] = {"enabled": verify_response_checkmac}
    if verify_response_checkmac:
        verification["checkmac_valid"] = verify_checkmac(response)

    return {
        "request": {
            "MerchantID": payload["MerchantID"],
            "MerchantTradeNo": payload["MerchantTradeNo"],
            "TimeStamp": payload["TimeStamp"],
            "PlatformID": payload["PlatformID"],
        },
        "response": response,
        "verification": verification,
    }
