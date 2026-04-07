"""Smoke test entry for all tools in this MVP."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools.trade_tools import query_trade_info


def test_query_trade_info_smoke(monkeypatch):
    # Use mocked response to keep test deterministic and credential-free.
    monkeypatch.setattr("tools.trade_tools.MERCHANT_ID", "3002607")
    monkeypatch.setattr("tools.trade_tools.PLATFORM_ID", "")
    monkeypatch.setattr("tools.trade_tools.generate_checkmac", lambda params: "REQ_MAC")
    monkeypatch.setattr(
        "tools.trade_tools.post_form",
        lambda endpoint_key, payload: {
            "MerchantID": payload["MerchantID"],
            "MerchantTradeNo": payload["MerchantTradeNo"],
            "TradeStatus": "0",
            "CheckMacValue": "RESP_MAC",
        },
    )
    monkeypatch.setattr("tools.trade_tools.verify_checkmac", lambda response: True)

    result = query_trade_info("T202604070001", timestamp=1712476800)
    assert result["response"]["TradeStatus"] in {"0", "1", "10200095"}
