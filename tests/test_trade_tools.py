import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import trade_tools


def test_query_trade_info_success(monkeypatch):
    monkeypatch.setattr(trade_tools, "MERCHANT_ID", "3002607")
    monkeypatch.setattr(trade_tools, "PLATFORM_ID", "")
    monkeypatch.setattr(trade_tools, "generate_checkmac", lambda params: "REQ_MAC")

    def fake_post_form(endpoint_key, payload):
        assert endpoint_key == "query_trade_info"
        assert payload["CheckMacValue"] == "REQ_MAC"
        return {
            "MerchantID": payload["MerchantID"],
            "MerchantTradeNo": payload["MerchantTradeNo"],
            "TradeStatus": "1",
            "CheckMacValue": "RESP_MAC",
        }

    monkeypatch.setattr(trade_tools, "post_form", fake_post_form)
    monkeypatch.setattr(trade_tools, "verify_checkmac", lambda response: True)

    result = trade_tools.query_trade_info(
        merchant_trade_no="T202604070001",
        timestamp=1712476800,
    )
    assert result["request"]["MerchantTradeNo"] == "T202604070001"
    assert result["response"]["TradeStatus"] == "1"
    assert result["verification"]["checkmac_valid"] is True


def test_query_trade_info_checkmac_fail(monkeypatch):
    monkeypatch.setattr(trade_tools, "MERCHANT_ID", "3002607")
    monkeypatch.setattr(trade_tools, "PLATFORM_ID", "")
    monkeypatch.setattr(trade_tools, "generate_checkmac", lambda params: "REQ_MAC")
    monkeypatch.setattr(
        trade_tools,
        "post_form",
        lambda endpoint_key, payload: {"CheckMacValue": "BAD", "TradeStatus": "1"},
    )
    monkeypatch.setattr(trade_tools, "verify_checkmac", lambda response: False)

    result = trade_tools.query_trade_info(
        merchant_trade_no="T202604070001",
        timestamp=1712476800,
        verify_response_checkmac=True,
    )
    assert result["verification"]["checkmac_valid"] is False
