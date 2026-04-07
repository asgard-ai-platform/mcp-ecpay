"""Runtime configuration for ECPay MCP server."""

import os

from dotenv import load_dotenv

load_dotenv()

BASE_URL_STAGE = "https://payment-stage.ecpay.com.tw"
BASE_URL_PROD = "https://payment.ecpay.com.tw"
API_VERSION = "V5"

ECPAY_ENV = os.environ.get("ECPAY_ENV", "stage").strip().lower()
MERCHANT_ID = os.environ.get("ECPAY_MERCHANT_ID", "").strip()
HASH_KEY = os.environ.get("ECPAY_HASH_KEY", "").strip()
HASH_IV = os.environ.get("ECPAY_HASH_IV", "").strip()
PLATFORM_ID = os.environ.get("ECPAY_PLATFORM_ID", "").strip()
HTTP_TIMEOUT_SECONDS = int(os.environ.get("ECPAY_HTTP_TIMEOUT_SECONDS", "15"))
RETRY_COUNT = int(os.environ.get("ECPAY_RETRY_COUNT", "2"))
RETRY_BACKOFF_SECONDS = float(os.environ.get("ECPAY_RETRY_BACKOFF_SECONDS", "1.0"))

if ECPAY_ENV not in {"stage", "prod"}:
    raise RuntimeError("ECPAY_ENV must be either 'stage' or 'prod'")

BASE_URL = BASE_URL_STAGE if ECPAY_ENV == "stage" else BASE_URL_PROD

ENDPOINTS = {
    "query_trade_info": f"/Cashier/QueryTradeInfo/{API_VERSION}",
}


def get_url(endpoint_key: str) -> str:
    if endpoint_key not in ENDPOINTS:
        raise KeyError(f"Unknown endpoint key: {endpoint_key}")
    return f"{BASE_URL}{ENDPOINTS[endpoint_key]}"
