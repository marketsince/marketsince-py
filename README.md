# MarketSince — Python Client & Free Financial MCP Server

Zero-dependency Python client and CLI for **[MarketSince](https://marketsince.com/)** — primary-source US economic history (since 1774), SEC EDGAR company financials & point-in-time valuations, 1928–1961 NYSE stock prices, CFPB credit card agreements, and `CC BY 4.0` open research datasets.

- **Website:** https://marketsince.com/
- **Free MCP Server (Streamable HTTP):** `https://marketsince.com/mcp` (read-only, no API key required, 120 req/hr per IP)
- **Open Research Datasets (`CC BY 4.0`):** https://marketsince.com/open-datasets/
- **API & Terms:** https://marketsince.com/api/ · https://marketsince.com/terms/
- **Glama MCP Directory:** [Browse tools & test online in MCP Inspector on Glama](https://glama.ai/mcp/connectors/com.marketsince/marketsince)
- **Flagship Live Data Hubs:** [Inflation Calculator (1774–2026)](https://marketsince.com/inflation/) · [US Tariff Rates (1891–2025)](https://marketsince.com/us-tariff-rates/) · [30Y Mortgage Rates (1948–2026)](https://marketsince.com/mortgage-rates/) · [Gold (1792–2026)](https://marketsince.com/gold/) · [Fed Funds](https://marketsince.com/fed-funds-rate/) · [10Y Treasury](https://marketsince.com/10-year-treasury-yield/) · [National Debt (1790–2026)](https://marketsince.com/national-debt/) · [Affordability Index](https://marketsince.com/affordability-index/)

---

## Connect Directly as an MCP Server

You do not need Python to use MarketSince in AI assistants that support remote Streamable HTTP MCP servers (Claude, Cursor, VS Code, Windsurf, OpenCode, etc.).

### Claude Code / Generic MCP JSON Config

```json
{
  "mcpServers": {
    "marketsince": {
      "type": "http",
      "url": "https://marketsince.com/mcp"
    }
  }
}
```

### Exposed MCP Tools (8 Read-Only Tools)

| Tool | What It Returns |
|---|---|
| `search_marketsince` | Search 698 US/World Bank economic series, 6,215 SEC companies, 125 historical 1928–1961 NYSE stocks, and 613 CFPB card issuers |
| `convert_inflation` | Convert US dollar amounts between any two years from 1774 to the latest BLS CPI-U month |
| `get_series` | Primary-source economic & market series observations with source attribution and canonical URLs |
| `lookup_company` | Look up SEC-reporting US public companies (2009–present) by ticker or name |
| `get_historical_stock` | 1928–1961 yearly as-printed NYSE stock prices (Bank & Quotation Record, unadjusted nominal USD) |
| `get_stock_valuation` | Point-in-time month-end/quarter-end US stock prices (SEC Form 13F & N-PORT) and P/E, P/S, P/FCF, market cap |
| `lookup_card_agreements` | CFPB Credit Card Agreement Database APRs, annual fees, and late fees across 613 issuers & 11,429 cards (2011 Q3–2026 Q2) |
| `get_affordability` | MarketSince US Affordability Index (1950–2025, `CC BY 4.0`, DOI `10.5281/zenodo.25436451`) |

---

## Python Installation

```bash
pip install marketsince
```

Optional pandas support for loading open datasets directly into `DataFrame`s:

```bash
pip install "marketsince[pandas]"
```

Or install directly from GitHub:

```bash
pip install "git+https://github.com/marketsince/marketsince-py.git"
```

---

## Python Quickstart

### 1. Query the Live MarketSince MCP API (Zero Dependencies)

```python
import marketsince

# Convert $100 from 1920 to today's dollars (1774–present)
print(marketsince.convert_inflation(100, 1920))

# Search across economic series, SEC companies, historical NYSE stocks, and card issuers
print(marketsince.search("mortgage rates", kind="series", limit=5))

# Fetch Federal Funds Rate observations
fed = marketsince.get_series("rate_fedfunds_m", start_year=2020)
print(fed["name"], len(fed["observations"]))

# Get point-in-time SEC 13F/N-PORT stock prices & valuation multiples
aapl = marketsince.get_stock_valuation("AAPL", limit=12)
print(aapl["latest"])

# Look up CFPB credit card agreement APRs & fees
citi = marketsince.lookup_card_agreements("Citibank", card_limit=5)
print(citi["issuer"], citi["total_cards"], citi["recent_quarterly_medians"][-1])

# Inspect 1928–1961 as-printed NYSE stock prices
ibm = marketsince.get_historical_stock("IBM", start_year=1928, end_year=1935)
print(ibm["name"], len(ibm["yearly_summary"]))
```

### 2. Load MarketSince `CC BY 4.0` Open Research Datasets

All four open research datasets carry permanent Zenodo DOIs and are licensed under **CC BY 4.0** (free to reuse with attribution to **MarketSince / San Pratobornum LLC**):

```python
import marketsince

# Returns a list of dicts using only Python's standard library
rows = marketsince.load_dataset("affordability-index")
print(rows[0]["year"], rows[0]["index_pct_of_pay"])

# Or load directly as a pandas DataFrame
df = marketsince.load_dataset("everyday-prices", as_dataframe=True)
print(df[["year", "eggs_usd_per_dozen", "gasoline_usd_per_gallon"]].tail())
```

| Dataset Key | Title | Permanent Zenodo DOI |
|---|---|---|
| `affordability-index` | US Affordability Index (1950–2025) | `10.5281/zenodo.25436451` |
| `everyday-prices` | US Everyday Prices & Purchasing Power (1890–2026) | `10.5281/zenodo.25438090` |
| `treasury-securities` | US Treasury Marketable Securities, Year-End Statements (1953–2001) | `10.5281/zenodo.25438098` |
| `credit-card-rates` | US Credit Card Interest Rates & Top-15 Issuers (1972–2026) | `10.5281/zenodo.25454755` |

### 3. Command-Line Usage

```bash
marketsince inflation 100 1920
marketsince search "gold" --kind series --limit 5
marketsince series rate_fedfunds_m --start-year 2022
marketsince valuation AAPL --limit 6
marketsince cards "Chase" --card-limit 5
marketsince datasets
```

---

## License & Data Attribution

- **Client Code:** MIT License (`San Pratobornum LLC`).
- **Open Research Datasets (`load_dataset`):** Creative Commons Attribution 4.0 International (**CC BY 4.0**). Cite **MarketSince (San Pratobornum LLC)** with the corresponding Zenodo DOI.
- **API & Website Data:** Subject to the [MarketSince Terms of Use](https://marketsince.com/terms/) (free personal/research/agent use up to 120 req/hr per IP; primary federal government sources are attributed on every response).
