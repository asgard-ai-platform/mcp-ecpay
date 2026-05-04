# MCP 綠界 QueryTradeInfo

[![PyPI version](https://img.shields.io/pypi/v/mcp-ecpay)](https://pypi.org/project/mcp-ecpay/)
[![Python](https://img.shields.io/pypi/pyversions/mcp-ecpay)](https://pypi.org/project/mcp-ecpay/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-ecpay)](https://github.com/asgard-ai-platform/mcp-ecpay/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-ecpay)](https://github.com/asgard-ai-platform/mcp-ecpay/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-ecpay)](https://github.com/asgard-ai-platform/mcp-ecpay/commits/main)

綠界 **QueryTradeInfo**（`/Cashier/QueryTradeInfo/V5`）的 MCP 伺服器，透過 [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) 將簽名後的交易查詢能力暴露為 AI 可呼叫工具。

[English](README.md)

## 功能特色

- **一個 MCP 工具** — 依 `MerchantTradeNo` 查詢交易狀態
- **stdio JSON-RPC 2.0** — 標準 MCP 傳輸協定
- **`@mcp.tool()` 裝飾器** — 型別化工具註冊，回傳 deterministic dict
- **內建 CheckMacValue 支援** — 會簽 request，也可選擇驗證 response checksum
- **stage / prod 切換** — 由 `ECPAY_ENV` 控制
- **即時連線檢查 + mocked tests** — 可打真實 ECPay endpoint 驗證，也可離線測試

## 可用工具

| 工具 | 說明 |
|---|---|
| `query_trade_info` | 依 `merchant_trade_no` 查詢綠界交易狀態。可選 `timestamp`、`platform_id` 與 `verify_response_checkmac`。回傳 `request`、`response`、`verification` 三段資訊。 |

## 環境需求

- Python `3.10+`
- `uv`（建議）、`pip` 或 virtualenv workflow 皆可
- 目標環境所需的綠界商店參數（`ECPAY_MERCHANT_ID`、`ECPAY_HASH_KEY`、`ECPAY_HASH_IV`）

## 安裝

### 方式 1 — `uvx`（不安裝，按需執行）

```bash
uvx mcp-ecpay
```

### 方式 2 — `pip` / editable install

```bash
pip install mcp-ecpay
# 或從原始碼
pip install -e ".[dev]"
```

安裝後可直接使用 `mcp-ecpay` 指令。

### 方式 3 — 由原始碼安裝

```bash
git clone https://github.com/asgard-ai-platform/mcp-ecpay.git
cd mcp-ecpay
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python mcp_server.py
```

## 使用方式

伺服器透過 stdio 走 MCP 協定，依你的 client 加入設定：

### Claude Desktop

`~/Library/Application Support/Claude/claude_desktop_config.json`（macOS）
或 `%APPDATA%\Claude\claude_desktop_config.json`（Windows）：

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

加入專案 `.mcp.json`：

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

`~/.cursor/mcp.json`：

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

### 環境變數

| 變數 | 效果 |
|---|---|
| `ECPAY_ENV` | `stage` 或 `prod`，控制使用哪個 base URL。 |
| `ECPAY_MERCHANT_ID` | 每次 QueryTradeInfo request 都會帶上的 MerchantID。 |
| `ECPAY_HASH_KEY` | 用來產生 request `CheckMacValue` 的 HashKey。 |
| `ECPAY_HASH_IV` | 用來產生 request `CheckMacValue` 的 HashIV。 |
| `ECPAY_PLATFORM_ID` | 可選的 PlatformID。 |
| `ECPAY_HTTP_TIMEOUT_SECONDS` | HTTP timeout。 |
| `ECPAY_RETRY_COUNT` | transient failure 的 retry 次數。 |
| `ECPAY_RETRY_BACKOFF_SECONDS` | retry 間隔。 |
| `ECPAY_TEST_MERCHANT_TRADE_NO` | `scripts/auth/test_connection.py` 使用的測試交易編號。 |

MCP server 是由 client 啟動的，不是從你的 shell 啟動；在 `~/.zshrc` 或 `~/.bashrc` export 的變數 **不會** 自動進到 server。請把變數放進 client config 的 `env` 區塊，改完後重啟 client。

## 工具使用範例

> **You：** 幫我查這筆綠界交易在 stage 有沒有資料。

**AI call：** `ecpay - query_trade_info (MCP)(merchant_trade_no: "T202604070001")`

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

**Result：** Tool 已回傳解析後的綠界 response，並驗證 response `CheckMacValue`。

> **You：** 同一筆交易，但先不要驗 response checksum。

**AI call：** `ecpay - query_trade_info (MCP)(merchant_trade_no: "T202604070001", verify_response_checkmac: false)`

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

**Result：** 適合做原始 response 除錯，或只是想確認 endpoint / business status 時使用。

## 專案結構

```text
mcp-ecpay/
├── app.py                       # FastMCP 單例
├── mcp_server.py                # 入口（stdio 傳輸）
├── config/settings.py           # 綠界環境與 endpoint 選擇
├── connectors/rest_client.py    # 已簽名的 form POST helper
├── utils/checkmac.py            # CheckMacValue 產生與驗證
├── tools/trade_tools.py         # query_trade_info
├── scripts/auth/test_connection.py
└── tests/
    └── test_all_tools.py
```

## 開發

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

`tests/test_all_tools.py` 是 mocked smoke test；`scripts/auth/test_connection.py` 則會打真實 ECPay endpoint。

## 授權

MIT License — 詳見 [LICENSE](LICENSE)。

## 綠界整合注意事項與聲明

本專案對接的是 **綠界 QueryTradeInfo API**，不是公開匿名 endpoint。

> **請注意：** stage 與 production 的商店參數不同，`CheckMacValue` 也必須使用你帳號專屬的 `HashKey` / `HashIV` 正確計算。README 內的值與範例主要是整合示意，不是通用 merchant 參數。

Smoke test 成功只代表 QueryTradeInfo 這條 API 的帳密與簽名邏輯接通，不代表其他綠界 API 或商店功能也已同步開通。
