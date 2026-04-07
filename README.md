# mcp-ecpay

MCP server for ECPay QueryTradeInfo (`/Cashier/QueryTradeInfo/V5`).

## Features

- Query trade status by `MerchantTradeNo`
- Stage/production switch by `ECPAY_ENV`
- Request and response `CheckMacValue` support

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Required env:

- `ECPAY_MERCHANT_ID`
- `ECPAY_HASH_KEY`
- `ECPAY_HASH_IV`

Optional env:

- `ECPAY_ENV` (`stage` or `prod`)
- `ECPAY_PLATFORM_ID`
- `ECPAY_HTTP_TIMEOUT_SECONDS`
- `ECPAY_RETRY_COUNT`
- `ECPAY_RETRY_BACKOFF_SECONDS`

## Tool

### `query_trade_info`

Inputs:

- `merchant_trade_no` (string, required)
- `timestamp` (int, optional)
- `platform_id` (string, optional)
- `verify_response_checkmac` (bool, default `true`)

Output:

- `request`: sent request fields
- `response`: parsed ECPay response map
- `verification`: response checkmac result (when enabled)

## Verify

Run in strict order:

```bash
python scripts/auth/test_connection.py
python tests/test_all_tools.py
python mcp_server.py
```
