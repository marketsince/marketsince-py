"""MarketSince Python client for US economic history, SEC filings, and open research datasets."""

from __future__ import annotations

from typing import Any, Dict, Optional

from .client import DEFAULT_ENDPOINT, MarketSinceClient, MarketSinceError
from .datasets import OPEN_DATASETS, OpenDatasetInfo, list_datasets, load_dataset

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "DEFAULT_ENDPOINT",
    "MarketSinceClient",
    "MarketSinceError",
    "OPEN_DATASETS",
    "OpenDatasetInfo",
    "list_datasets",
    "load_dataset",
    "search",
    "convert_inflation",
    "get_series",
    "lookup_company",
    "get_historical_stock",
    "get_stock_valuation",
    "lookup_card_agreements",
    "get_affordability",
]

_default_client: Optional[MarketSinceClient] = None


def _client() -> MarketSinceClient:
    global _default_client
    if _default_client is None:
        _default_client = MarketSinceClient()
    return _default_client


def search(query: str, *, kind: str = "all", limit: int = 10) -> Dict[str, Any]:
    return _client().search(query, kind=kind, limit=limit)


def convert_inflation(amount: float, from_year: int, to_year: Optional[int] = None) -> Dict[str, Any]:
    return _client().convert_inflation(amount, from_year, to_year)


def get_series(
    series_id: str,
    *,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
    limit: int = 60,
) -> Dict[str, Any]:
    return _client().get_series(series_id, start_year=start_year, end_year=end_year, limit=limit)


def lookup_company(query: str, *, limit: int = 5) -> Dict[str, Any]:
    return _client().lookup_company(query, limit=limit)


def get_historical_stock(
    query: str,
    *,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
) -> Dict[str, Any]:
    return _client().get_historical_stock(query, start_year=start_year, end_year=end_year)


def get_stock_valuation(
    ticker_or_slug: str,
    *,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 24,
) -> Dict[str, Any]:
    return _client().get_stock_valuation(
        ticker_or_slug, start_date=start_date, end_date=end_date, limit=limit
    )


def lookup_card_agreements(
    query: str,
    *,
    include_cards: bool = True,
    card_limit: int = 15,
) -> Dict[str, Any]:
    return _client().lookup_card_agreements(
        query, include_cards=include_cards, card_limit=card_limit
    )


def get_affordability(
    *,
    year: Optional[int] = None,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
) -> Dict[str, Any]:
    return _client().get_affordability(year=year, start_year=start_year, end_year=end_year)
