# MCP 綠界 QueryTradeInfo

![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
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

## 快速開始

### 環境需求

- Python `3.10+`
- `uv`（建議）、`pip` 或 virtualenv 工作流程擇一
- 目標環境所需的綠界商店憑證（`ECPAY_MERCHANT_ID`、`ECPAY_HASH_KEY`、`ECPAY_HASH_IV`）

### 安裝

`mcp-ecpay` 尚未發布到 PyPI，請由 GitHub 安裝：

```bash
pip install git+https://github.com/asgard-ai-platform/mcp-ecpay.git
```

安裝後即可使用 `mcp-ecpay` 指令。也可以不安裝，直接按需執行：

```bash
uvx --from git+https://github.com/asgard-ai-platform/mcp-ecpay.git mcp-ecpay
```

或由原始碼安裝：

```bash
git clone https://github.com/asgard-ai-platform/mcp-ecpay.git
cd mcp-ecpay
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python mcp_server.py
```

請至綠界商店後台取得目標環境的商店代號、HashKey 與 HashIV（stage 與 production 的憑證不同）。

### 搭配 Claude Code 使用

透過 Claude CLI 加入伺服器：

```bash
claude mcp add --transport stdio ecpay -e ECPAY_ENV=stage -e ECPAY_MERCHANT_ID=your-merchant-id -e ECPAY_HASH_KEY=your-hash-key -e ECPAY_HASH_IV=your-hash-iv -- mcp-ecpay
```

或是由原始碼 checkout 執行時，加入專案的 `.mcp.json`：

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
        "ECPAY_MERCHANT_ID": "your-merchant-id",
        "ECPAY_HASH_KEY": "your-hash-key",
        "ECPAY_HASH_IV": "your-hash-iv",
        "ECPAY_PLATFORM_ID": ""
      }
    }
  }
}
```

### 搭配 Claude Desktop 使用

`~/Library/Application Support/Claude/claude_desktop_config.json`（macOS）
或 `%APPDATA%\Claude\claude_desktop_config.json`（Windows）：

```json
{
  "mcpServers": {
    "ecpay": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/asgard-ai-platform/mcp-ecpay.git", "mcp-ecpay"],
      "env": {
        "ECPAY_ENV": "stage",
        "ECPAY_MERCHANT_ID": "your-merchant-id",
        "ECPAY_HASH_KEY": "your-hash-key",
        "ECPAY_HASH_IV": "your-hash-iv",
        "ECPAY_PLATFORM_ID": ""
      }
    }
  }
}
```

### 搭配 Cursor 使用

`~/.cursor/mcp.json`：

```json
{
  "mcpServers": {
    "ecpay": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/asgard-ai-platform/mcp-ecpay.git", "mcp-ecpay"],
      "env": {
        "ECPAY_ENV": "stage",
        "ECPAY_MERCHANT_ID": "your-merchant-id",
        "ECPAY_HASH_KEY": "your-hash-key",
        "ECPAY_HASH_IV": "your-hash-iv"
      }
    }
  }
}
```

### 環境變數

| 變數 | 效果 |
|---|---|
| `ECPAY_ENV` | `stage` 或 `prod`，控制請求使用的 base URL。 |
| `ECPAY_MERCHANT_ID` | 每次 QueryTradeInfo 請求都會帶上的商店代號。 |
| `ECPAY_HASH_KEY` | 用來產生請求 `CheckMacValue` 的 HashKey。 |
| `ECPAY_HASH_IV` | 用來產生請求 `CheckMacValue` 的 HashIV。 |
| `ECPAY_PLATFORM_ID` | 選填，傳給綠界的平台代號。 |
| `ECPAY_HTTP_TIMEOUT_SECONDS` | 請求的 HTTP 逾時秒數。 |
| `ECPAY_RETRY_COUNT` | 暫時性失敗的重試次數。 |
| `ECPAY_RETRY_BACKOFF_SECONDS` | 重試之間的間隔秒數。 |
| `ECPAY_TEST_MERCHANT_TRADE_NO` | `scripts/auth/test_connection.py` 使用的測試交易編號。 |

MCP 伺服器是由 MCP client 啟動，而不是由你的 shell 啟動；在 `~/.zshrc` 或 `~/.bashrc` 中 export 的變數**不會**傳給伺服器。請把變數放進 client 設定的 `env` 區塊，修改後重新啟動 client。

## 工具（1）

| 工具 | 說明 |
|---|---|
| `query_trade_info` | 依 `merchant_trade_no` 查詢綠界訂單狀態。可選填 `timestamp`、`platform_id` 與 `verify_response_checkmac`。回傳 `request`、`response`、`verification` 三個區塊。 |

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
