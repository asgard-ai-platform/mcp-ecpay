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

### Staging test credentials

This repo now includes a committed `.env.test` with ECPay staging credentials for smoke tests.

Use it like this:

```bash
cp .env.test .env
```

If you need to keep your own local `.env`, you can also temporarily swap it in:

```bash
cp .env .env.local.backup
cp .env.test .env
# run tests
mv .env.local.backup .env
```

The committed `.env.test` is intended for staging verification only. Do not use it for production.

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
- `ECPAY_TEST_MERCHANT_TRADE_NO` (used by `scripts/auth/test_connection.py`)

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
cp .env.test .env
python scripts/auth/test_connection.py
PYTHONPATH=. pytest -q
python mcp_server.py
```

Expected staging smoke-test result:

- `scripts/auth/test_connection.py` should return HTTP `200`
- `query_trade_info` should return a parsed response dict instead of `500`
- `PYTHONPATH=. pytest -q` should pass
