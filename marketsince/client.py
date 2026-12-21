"""Zero-dependency client for the MarketSince read-only MCP API (JSON-RPC 2.0)."""

from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

DEFAULT_ENDPOINT = "https://marketsince.com/mcp"
DEFAULT_USER_AGENT = "marketsince-py/0.1.0 (+https://github.com/marketsince/marketsince-py)"


class MarketSinceError(RuntimeError):
    """Raised when the MarketSince API returns an HTTP, JSON-RPC, or tool error."""

    def __init__(self, message: str, *, status_code: Optional[int] = None, code: Optional[int] = None):
        super().__init__(message)
        self.status_code = status_code
        self.code = code


def _default_ssl_context() -> ssl.SSLContext:
    """Use certifi CA bundle automatically if installed (helpful on macOS framework Python)."""
    try:
        import certifi  # type: ignore

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


class MarketSinceClient:
    """Read-only client for the MarketSince Streamable HTTP MCP endpoint.

    No API key is required. Free public usage is metered at 120 requests/hour per IP.
    See https://marketsince.com/api/ and https://marketsince.com/terms/ for details.
    """

    def __init__(
        self,
        endpoint: str = DEFAULT_ENDPOINT,
        *,
        timeout: float = 20.0,
        user_agent: str = DEFAULT_USER_AGENT,
        ssl_context: Optional[ssl.SSLContext] = None,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.timeout = timeout
        self.user_agent = user_agent
        self.ssl_context = ssl_context or _default_ssl_context()
        self._req_id = 0

    def _next_id(self) -> int:
        self._req_id += 1
        return self._req_id

    def _request_json(self, method: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        headers = {
            "Accept": "application/json",
            "User-Agent": self.user_agent,
        }
        data: Optional[bytes] = None
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"

        req = urllib.request.Request(self.endpoint, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=self.ssl_context) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw)
        except urllib.error.HTTPError as exc:
            body = ""
            try:
                body = exc.read().decode("utf-8", errors="replace")
            except Exception:
                pass
            raise MarketSinceError(
                f"HTTP {exc.code} from {self.endpoint}: {body[:300] or exc.reason}",
                status_code=exc.code,
            ) from exc
        except urllib.error.URLError as exc:
            raise MarketSinceError(f"Network error contacting {self.endpoint}: {exc.reason}") from exc

    def server_info(self) -> Dict[str, Any]:
        """Return GET /mcp metadata (server version, capabilities, terms, rate limits)."""
        return self._request_json("GET")

    def rpc(self, method: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Send a raw JSON-RPC 2.0 request to the MCP endpoint."""
        payload: Dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": self._next_id(),
            "method": method,
        }
        if params is not None:
            payload["params"] = params
        resp = self._request_json("POST", payload)
        if "error" in resp and resp["error"] is not None:
            err = resp["error"]
            raise MarketSinceError(
                err.get("message", "Unknown JSON-RPC error"),
                code=err.get("code"),
            )
        return resp.get("result")

    def list_tools(self) -> List[Dict[str, Any]]:
        """List all tools exposed by the MarketSince MCP server."""
        result = self.rpc("tools/list") or {}
        return list(result.get("tools", []))

    def call_tool(self, name: str, arguments: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Invoke an MCP tool by name and return its parsed JSON payload."""
        result = self.rpc("tools/call", {"name": name, "arguments": arguments or {}}) or {}
        content = result.get("content") or []
        text = ""
        if content and isinstance(content, list) and isinstance(content[0], dict):
            text = content[0].get("text", "")
        parsed: Dict[str, Any]
        try:
            parsed = json.loads(text) if text else {}
        except json.JSONDecodeError:
            parsed = {"text": text}
        if result.get("isError"):
            msg = parsed.get("error") if isinstance(parsed, dict) else str(parsed)
            raise MarketSinceError(msg or f"Tool '{name}' returned an error.")
        return parsed

    # --- High-level typed helpers for all 8 MarketSince MCP tools ---

    def search(self, query: str, *, kind: str = "all", limit: int = 10) -> Dict[str, Any]:
        """Search economic series, SEC companies, 1928-1961 NYSE stocks, and CFPB card issuers."""
        return self.call_tool(
            "search_marketsince",
            {"query": query, "kind": kind, "limit": limit},
        )

    def convert_inflation(
        self,
        amount: float,
        from_year: int,
        to_year: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Convert US dollars between any two years from 1774 to the latest BLS CPI month."""
        args: Dict[str, Any] = {"amount": amount, "from_year": from_year}
        if to_year is not None:
            args["to_year"] = to_year
        return self.call_tool("convert_inflation", args)

    def get_series(
        self,
        series_id: str,
        *,
        start_year: Optional[int] = None,
        end_year: Optional[int] = None,
        limit: int = 60,
    ) -> Dict[str, Any]:
        """Retrieve observations for a published US government or World Bank economic series."""
        args: Dict[str, Any] = {"series_id": series_id, "limit": limit}
        if start_year is not None:
            args["start_year"] = start_year
        if end_year is not None:
            args["end_year"] = end_year
        return self.call_tool("get_series", args)

    def lookup_company(self, query: str, *, limit: int = 5) -> Dict[str, Any]:
        """Look up SEC-reporting US public companies (2009-present) by ticker or name."""
        return self.call_tool("lookup_company", {"query": query, "limit": limit})

    def get_historical_stock(
        self,
        query: str,
        *,
        start_year: Optional[int] = None,
        end_year: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Retrieve 1928-1961 yearly NYSE stock prices (as-printed nominal USD, unadjusted)."""
        args: Dict[str, Any] = {"query": query}
        if start_year is not None:
            args["start_year"] = start_year
        if end_year is not None:
            args["end_year"] = end_year
        return self.call_tool("get_historical_stock", args)

    def get_stock_valuation(
        self,
        ticker_or_slug: str,
        *,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 24,
    ) -> Dict[str, Any]:
        """Retrieve SEC 13F/N-PORT stock prices and point-in-time valuation multiples."""
        args: Dict[str, Any] = {"ticker_or_slug": ticker_or_slug, "limit": limit}
        if start_date is not None:
            args["start_date"] = start_date
        if end_date is not None:
            args["end_date"] = end_date
        return self.call_tool("get_stock_valuation", args)

    def lookup_card_agreements(
        self,
        query: str,
        *,
        include_cards: bool = True,
        card_limit: int = 15,
    ) -> Dict[str, Any]:
        """Look up CFPB credit card agreement APRs, annual fees, and late fees (2011 Q3-2026 Q2)."""
        return self.call_tool(
            "lookup_card_agreements",
            {"query": query, "include_cards": include_cards, "card_limit": card_limit},
        )

    def get_affordability(
        self,
        *,
        year: Optional[int] = None,
        start_year: Optional[int] = None,
        end_year: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Retrieve the MarketSince US Affordability Index (1950-2025, CC BY 4.0)."""
        args: Dict[str, Any] = {}
        if year is not None:
            args["year"] = year
        if start_year is not None:
            args["start_year"] = start_year
        if end_year is not None:
            args["end_year"] = end_year
        return self.call_tool("get_affordability", args)
