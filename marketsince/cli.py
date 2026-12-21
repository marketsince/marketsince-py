"""Command-line interface for MarketSince."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .client import MarketSinceClient, MarketSinceError
from .datasets import list_datasets


def _print_json(data: object) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="marketsince",
        description="Query US economic history, SEC filings, and CFPB credit card data via MarketSince.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search series, companies, historical NYSE stocks, and card issuers")
    p_search.add_argument("query", help="Search terms")
    p_search.add_argument("--kind", default="all", choices=["all", "series", "company", "historical_stock", "card_issuer"])
    p_search.add_argument("--limit", type=int, default=10)

    p_inf = sub.add_parser("inflation", help="Convert US dollars between any two years (1774-present)")
    p_inf.add_argument("amount", type=float)
    p_inf.add_argument("from_year", type=int)
    p_inf.add_argument("to_year", type=int, nargs="?", default=None)

    p_ser = sub.add_parser("series", help="Fetch observations for an economic series")
    p_ser.add_argument("series_id", help="Series ID or slug (e.g., rate_fedfunds_m)")
    p_ser.add_argument("--start-year", type=int, default=None)
    p_ser.add_argument("--end-year", type=int, default=None)
    p_ser.add_argument("--limit", type=int, default=60)

    p_co = sub.add_parser("company", help="Look up SEC-reporting public companies")
    p_co.add_argument("query")
    p_co.add_argument("--limit", type=int, default=5)

    p_val = sub.add_parser("valuation", help="Get SEC 13F/N-PORT stock price & valuation multiples")
    p_val.add_argument("ticker_or_slug")
    p_val.add_argument("--limit", type=int, default=12)

    p_hist = sub.add_parser("historical-stock", help="Get 1928-1961 as-printed NYSE stock prices")
    p_hist.add_argument("query")
    p_hist.add_argument("--start-year", type=int, default=None)
    p_hist.add_argument("--end-year", type=int, default=None)

    p_cards = sub.add_parser("cards", help="Look up CFPB credit card agreement APRs & fees")
    p_cards.add_argument("query")
    p_cards.add_argument("--card-limit", type=int, default=10)

    p_aff = sub.add_parser("affordability", help="Get the US Affordability Index (1950-2025)")
    p_aff.add_argument("--year", type=int, default=None)
    p_aff.add_argument("--start-year", type=int, default=None)
    p_aff.add_argument("--end-year", type=int, default=None)

    sub.add_parser("datasets", help="List CC BY 4.0 open research datasets with Zenodo DOIs")

    args = parser.parse_args(argv)
    client = MarketSinceClient()

    try:
        if args.command == "search":
            _print_json(client.search(args.query, kind=args.kind, limit=args.limit))
        elif args.command == "inflation":
            _print_json(client.convert_inflation(args.amount, args.from_year, args.to_year))
        elif args.command == "series":
            _print_json(
                client.get_series(
                    args.series_id,
                    start_year=args.start_year,
                    end_year=args.end_year,
                    limit=args.limit,
                )
            )
        elif args.command == "company":
            _print_json(client.lookup_company(args.query, limit=args.limit))
        elif args.command == "valuation":
            _print_json(client.get_stock_valuation(args.ticker_or_slug, limit=args.limit))
        elif args.command == "historical-stock":
            _print_json(
                client.get_historical_stock(
                    args.query, start_year=args.start_year, end_year=args.end_year
                )
            )
        elif args.command == "cards":
            _print_json(client.lookup_card_agreements(args.query, card_limit=args.card_limit))
        elif args.command == "affordability":
            _print_json(
                client.get_affordability(
                    year=args.year, start_year=args.start_year, end_year=args.end_year
                )
            )
        elif args.command == "datasets":
            _print_json([d.__dict__ for d in list_datasets()])
    except MarketSinceError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
