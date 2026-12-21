"""Direct loaders for MarketSince's CC BY 4.0 open research datasets."""

from __future__ import annotations

import csv
import io
import ssl
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Union

from .client import DEFAULT_USER_AGENT, MarketSinceError, _default_ssl_context

GITHUB_RAW_BASE = "https://raw.githubusercontent.com/marketsince/open-datasets/main"


@dataclass(frozen=True)
class OpenDatasetInfo:
    """Metadata for a published MarketSince CC BY 4.0 open research dataset."""

    key: str
    title: str
    span: str
    license: str
    doi: str
    page_url: str
    csv_url: str
    zenodo_url: str
    huggingface_url: str
    kaggle_url: str


OPEN_DATASETS: Dict[str, OpenDatasetInfo] = {
    "affordability-index": OpenDatasetInfo(
        key="affordability-index",
        title="US Affordability Index (1950-2025)",
        span="1950-2025",
        license="CC BY 4.0",
        doi="10.5281/zenodo.25436451",
        page_url="https://marketsince.com/affordability-index/",
        csv_url=f"{GITHUB_RAW_BASE}/affordability-index/affordability_index_1950_2025.csv",
        zenodo_url="https://doi.org/10.5281/zenodo.25436451",
        huggingface_url="https://huggingface.co/datasets/marketsince/affordability-index-1950-2025",
        kaggle_url="https://www.kaggle.com/datasets/marketsince/us-affordability-index-1950-2025",
    ),
    "everyday-prices": OpenDatasetInfo(
        key="everyday-prices",
        title="US Everyday Prices & Purchasing Power (1890-2026)",
        span="1890-2026",
        license="CC BY 4.0",
        doi="10.5281/zenodo.25438090",
        page_url="https://marketsince.com/prices/",
        csv_url=f"{GITHUB_RAW_BASE}/us-everyday-prices/us_everyday_prices_1890_2026.csv",
        zenodo_url="https://doi.org/10.5281/zenodo.25438090",
        huggingface_url="https://huggingface.co/datasets/marketsince/us-everyday-prices-1890-2026",
        kaggle_url="https://www.kaggle.com/datasets/marketsince/us-everyday-prices-1890-2026",
    ),
    "treasury-securities": OpenDatasetInfo(
        key="treasury-securities",
        title="US Treasury Marketable Securities, Year-End Statements (1953-2001)",
        span="1953-2001",
        license="CC BY 4.0",
        doi="10.5281/zenodo.25438098",
        page_url="https://marketsince.com/treasury-securities/",
        csv_url=f"{GITHUB_RAW_BASE}/treasury-securities-mspd/treasury_securities_mspd_december_1953_2001.csv",
        zenodo_url="https://doi.org/10.5281/zenodo.25438098",
        huggingface_url="https://huggingface.co/datasets/marketsince/us-treasury-securities-year-end-1953-2001",
        kaggle_url="https://www.kaggle.com/datasets/marketsince/us-treasury-securities-year-end-1953-2001",
    ),
    "credit-card-rates": OpenDatasetInfo(
        key="credit-card-rates",
        title="US Credit Card Interest Rates & Top-15 Issuers (1972-2026)",
        span="1972-2026",
        license="CC BY 4.0",
        doi="10.5281/zenodo.25454755",
        page_url="https://marketsince.com/credit-card-rates/",
        csv_url=f"{GITHUB_RAW_BASE}/credit-card-rates-and-issuers/credit_card_rates_and_issuers_1972_2026.csv",
        zenodo_url="https://doi.org/10.5281/zenodo.25454755",
        huggingface_url="https://huggingface.co/datasets/marketsince/us-credit-card-rates-and-issuers-1972-2026",
        kaggle_url="https://www.kaggle.com/datasets/marketsince/us-credit-card-rates-and-issuers-1972-2026",
    ),
}


def list_datasets() -> List[OpenDatasetInfo]:
    """Return metadata for all published MarketSince CC BY 4.0 open datasets."""
    return list(OPEN_DATASETS.values())


def load_dataset(
    name: str,
    *,
    as_dataframe: bool = False,
    timeout: float = 30.0,
    ssl_context: Optional[ssl.SSLContext] = None,
) -> Union[List[Dict[str, str]], Any]:
    """Download a MarketSince CC BY 4.0 open dataset CSV.

    Parameters
    ----------
    name:
        One of: ``"affordability-index"``, ``"everyday-prices"``,
        ``"treasury-securities"``, or ``"credit-card-rates"``.
    as_dataframe:
        If ``True``, return a ``pandas.DataFrame`` (requires ``pandas``).
        Otherwise returns a list of row dictionaries via stdlib ``csv.DictReader``.
    """
    key = name.strip().lower().replace("_", "-")
    if key not in OPEN_DATASETS:
        valid = ", ".join(sorted(OPEN_DATASETS))
        raise ValueError(f"Unknown dataset '{name}'. Available datasets: {valid}")

    info = OPEN_DATASETS[key]
    req = urllib.request.Request(
        info.csv_url,
        headers={"User-Agent": DEFAULT_USER_AGENT, "Accept": "text/csv, text/plain"},
    )
    ctx = ssl_context or _default_ssl_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            text = resp.read().decode("utf-8")
    except (urllib.error.HTTPError, urllib.error.URLError) as exc:
        raise MarketSinceError(f"Failed to download dataset '{key}' from {info.csv_url}: {exc}") from exc

    if as_dataframe:
        try:
            import pandas as pd  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "pandas is required when as_dataframe=True. Install with: pip install 'marketsince[pandas]'"
            ) from exc
        return pd.read_csv(io.StringIO(text))

    return list(csv.DictReader(io.StringIO(text)))
