# MCP ECPay QueryTradeInfo

[![PyPI version](https://img.shields.io/pypi/v/mcp-ecpay)](https://pypi.org/project/mcp-ecpay/)
[![Python](https://img.shields.io/pypi/pyversions/mcp-ecpay)](https://pypi.org/project/mcp-ecpay/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-ecpay)](https://github.com/asgard-ai-platform/mcp-ecpay/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-ecpay)](https://github.com/asgard-ai-platform/mcp-ecpay/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-ecpay)](https://github.com/asgard-ai-platform/mcp-ecpay/commits/main)

An MCP server for **ECPay QueryTradeInfo** (`/Cashier/QueryTradeInfo/V5`), exposing signed trade-status lookups over [Model Context Protocol (MCP)](https://modelcontextprotocol.io/).

[繁體中文](README.zh-TW.md)

## Features

- **One MCP tool** — query a trade by `MerchantTradeNo`
- **stdio JSON-RPC 2.0** — standard MCP transport protocol
- **`@mcp.tool()` decorator** — typed tool registration with deterministic dict output
- **Built-in CheckMacValue support** — signs requests and optionally verifies the response checksum
- **Stage / production switch** — controlled by `ECPAY_ENV`
- **Live connection check plus mocked tests** — smoke test the real ECPay endpoint, keep unit tests deterministic

## Available Tools

| Tool | Description |
|---|---|
| `query_trade_info` | Query ECPay order status by `merchant_trade_no`. Accepts optional `timestamp`, optional `platform_id`, and `verify_response_checkmac`. Returns `request`, `response`, and `verification` blocks. |

## Requirements

- Python `3.10+`
- One of: `uv` (recommended), `pip`, or a virtualenv workflow
- ECPay credentials for the target environment (`ECPAY_MERCHANT_ID`, `ECPAY_HASH_KEY`, `ECPAY_HASH_IV`)

## Installation

### Option 1 — `uvx` (no install, runs on demand)

```bash
uvx mcp-ecpay
```

### Option 2 — `pip` / editable install

```bash
pip install mcp-ecpay
# or from source
pip install -e ".[dev]"
```

After install, the `mcp-ecpay` console script is available.

### Option 3 — From source

```bash
git clone https://github.com/asgard-ai-platform/mcp-ecpay.git
cd mcp-ecpay
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python mcp_server.py
```

## Usage

The server speaks MCP over stdio. Add it to your client of choice:

### Claude Desktop

`~/Library/Application Support/Claude/claude_desktop_config.json` (macOS)
or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "ecpay": {
      "command": "uvx",
      "args": ["mcp-ecpay"],
      "env": {
        "ECPAY_ENV": "stage",
        "ECPAY_MERCHANT_ID": "your_merchant_id",
        "ECPAY_HASH_KEY": "your_hash_key",
        "ECPAY_HASH_IV": "your_hash_iv",
        "ECPAY_PLATFORM_ID": ""
      }
    }
  }
}
```

### Claude Code

Add to your project's `.mcp.json`:

```json
{
  "mcpServers": {
    "ecpay": {
      "command": "python",
      "args": ["mcp_server.py"],
      "cwd": "${PWD}",
      "env": {
        "PYTHONPATH": ".",
        "ECPAY_ENV": "stage",
        "ECPAY_MERCHANT_ID": "your_merchant_id",
        "ECPAY_HASH_KEY": "your_hash_key",
        "ECPAY_HASH_IV": "your_hash_iv",
        "ECPAY_PLATFORM_ID": ""
      }
    }
  }
}
```

### Cursor

`~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "ecpay": {
      "command": "uvx",
      "args": ["mcp-ecpay"],
      "env": {
        "ECPAY_ENV": "stage",
        "ECPAY_MERCHANT_ID": "your_merchant_id",
        "ECPAY_HASH_KEY": "your_hash_key",
        "ECPAY_HASH_IV": "your_hash_iv"
      }
    }
  }
}
```

### Environment Variables

| Variable | Effect |
|---|---|
| `ECPAY_ENV` | `stage` or `prod`. Controls the base URL used for requests. |
| `ECPAY_MERCHANT_ID` | Merchant ID used in every QueryTradeInfo request. |
| `ECPAY_HASH_KEY` | HashKey used to generate request `CheckMacValue`. |
| `ECPAY_HASH_IV` | HashIV used to generate request `CheckMacValue`. |
| `ECPAY_PLATFORM_ID` | Optional platform ID passed to ECPay. |
| `ECPAY_HTTP_TIMEOUT_SECONDS` | HTTP timeout for the request. |
| `ECPAY_RETRY_COUNT` | Retry count for transient failures. |
| `ECPAY_RETRY_BACKOFF_SECONDS` | Backoff between retries. |
| `ECPAY_TEST_MERCHANT_TRADE_NO` | Test trade number used by `scripts/auth/test_connection.py`. |

MCP servers are launched by the MCP client, not by your shell — exporting a variable in `~/.zshrc` or `~/.bashrc` **will not** reach the server. Set variables in the client config's `env` block and restart the client after editing.

## Example Tool Usage

> **You:** Check whether this ECPay trade exists in staging.

**AI call:** `ecpay - query_trade_info (MCP)(merchant_trade_no: "T202604070001")`

```json
{
  "request": {
    "MerchantID": "3002607",
    "MerchantTradeNo": "T202604070001",
    "TimeStamp": "1712476800",
    "PlatformID": ""
  },
  "response": {
    "MerchantTradeNo": "T202604070001",
    "TradeStatus": "0",
    "CheckMacValue": "..."
  },
  "verification": {
    "enabled": true,
    "checkmac_valid": true
  }
}
```

**Result:** The tool returned the parsed ECPay response and verified the response `CheckMacValue`.

> **You:** Query the same order but skip response checksum verification.

**AI call:** `ecpay - query_trade_info (MCP)(merchant_trade_no: "T202604070001", verify_response_checkmac: false)`

```json
{
  "request": {
    "MerchantTradeNo": "T202604070001"
  },
  "response": {
    "TradeStatus": "0"
  },
  "verification": {
    "enabled": false
  }
}
```

**Result:** Useful for debugging raw responses when you only care about connectivity or business status.

## Project Structure

```text
mcp-ecpay/
├── app.py                       # FastMCP singleton
├── mcp_server.py                # Entry point (stdio transport)
├── config/settings.py           # ECPay environment and endpoint selection
├── connectors/rest_client.py    # Signed form POST helper
├── utils/checkmac.py            # CheckMacValue generation and verification
├── tools/trade_tools.py         # query_trade_info
├── scripts/auth/test_connection.py
└── tests/
    └── test_all_tools.py
```

## Development

```bash
# Setup
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env

# Live connection check
python scripts/auth/test_connection.py

# Run tests
PYTHONPATH=. pytest -q

# Run server locally
python mcp_server.py
```

See `tests/test_all_tools.py` for the mocked smoke test and `scripts/auth/test_connection.py` for the live endpoint probe.

## License

MIT License — see [LICENSE](LICENSE) for details.

## ECPay Integration Notes & Disclaimer

This project targets **ECPay's authenticated QueryTradeInfo API**. It is not a public anonymous endpoint.

> **Please note:** Stage and production credentials differ, and `CheckMacValue` must be generated with the exact merchant-specific `HashKey` / `HashIV` pair assigned to your account. Treat the examples in this README as integration illustrations, not universal merchant values.

A successful smoke test proves that your credentials and signature logic are wired correctly for QueryTradeInfo, but it does not imply that other ECPay APIs or merchant features are configured for the same account.
