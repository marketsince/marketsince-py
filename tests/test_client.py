"""Unit tests for the marketsince Python client (offline mocks + dataset registry checks)."""

from __future__ import annotations

import io
import json
import unittest
from unittest.mock import patch

import marketsince
from marketsince import MarketSinceClient, MarketSinceError, list_datasets, load_dataset


class _FakeHTTPResponse:
    def __init__(self, payload: object) -> None:
        raw = payload if isinstance(payload, str) else json.dumps(payload)
        self._buf = io.BytesIO(raw.encode("utf-8"))

    def read(self) -> bytes:
        return self._buf.read()

    def __enter__(self) -> "_FakeHTTPResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None


class MarketSinceClientTests(unittest.TestCase):
    def test_convert_inflation_parses_tool_result(self) -> None:
        fake_rpc = {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {
                "isError": False,
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(
                            {
                                "amount": 100,
                                "from_year": 1920,
                                "to": "2026",
                                "converted_usd": 1620.5,
                                "url": "https://marketsince.com/inflation/1920/",
                            }
                        ),
                    }
                ],
            },
        }
        client = MarketSinceClient()
        with patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(fake_rpc)) as mock_open:
            out = client.convert_inflation(100, 1920)
        self.assertEqual(out["converted_usd"], 1620.5)
        self.assertEqual(out["from_year"], 1920)
        req = mock_open.call_args.args[0]
        sent = json.loads(req.data.decode("utf-8"))
        self.assertEqual(sent["method"], "tools/call")
        self.assertEqual(sent["params"]["name"], "convert_inflation")
        self.assertEqual(sent["params"]["arguments"], {"amount": 100, "from_year": 1920})

    def test_tool_error_raises_marketsince_error(self) -> None:
        fake_rpc = {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {
                "isError": True,
                "content": [{"type": "text", "text": json.dumps({"error": "Series not found"})}],
            },
        }
        client = MarketSinceClient()
        with patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(fake_rpc)):
            with self.assertRaises(MarketSinceError) as ctx:
                client.get_series("does-not-exist")
        self.assertIn("Series not found", str(ctx.exception))

    def test_rpc_error_raises_marketsince_error(self) -> None:
        fake_rpc = {
            "jsonrpc": "2.0",
            "id": 1,
            "error": {"code": -32601, "message": "Method not found"},
        }
        client = MarketSinceClient()
        with patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(fake_rpc)):
            with self.assertRaises(MarketSinceError) as ctx:
                client.rpc("unknown/method")
        self.assertEqual(ctx.exception.code, -32601)

    def test_open_datasets_registry_has_all_four_dois(self) -> None:
        ds = {d.key: d for d in list_datasets()}
        self.assertEqual(
            set(ds.keys()),
            {"affordability-index", "everyday-prices", "treasury-securities", "credit-card-rates"},
        )
        for info in ds.values():
            self.assertEqual(info.license, "CC BY 4.0")
            self.assertTrue(info.doi.startswith("10.5281/zenodo."))
            self.assertTrue(info.csv_url.startswith("https://raw.githubusercontent.com/marketsince/open-datasets/main/"))

    def test_load_dataset_parses_csv(self) -> None:
        sample_csv = "year,index_pct_of_pay\n1950,64.1\n2025,91.6\n"
        with patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(sample_csv)):
            rows = load_dataset("affordability_index")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["year"], "1950")
        self.assertEqual(rows[1]["index_pct_of_pay"], "91.6")

    def test_load_unknown_dataset_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            load_dataset("nonexistent")

    def test_version_exported(self) -> None:
        self.assertEqual(marketsince.__version__, "0.1.0")


if __name__ == "__main__":
    unittest.main()
