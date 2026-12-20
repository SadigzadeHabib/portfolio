"""Series, KPI windows and alert thresholds. Tune the monitor here, not in the code."""
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
REPORT_DIR = PROJECT_DIR / "reports"

RAW = "https://raw.githubusercontent.com/datasets/{path}"

# Public-domain series, refreshed daily by the Open Knowledge "datasets" project:
#   exchange-rates: Federal Reserve H.10 (local currency per USD), PDDL
#   oil-prices / natural-gas: U.S. Energy Information Administration spot prices, public domain
SERIES = {
    "usd_cad": {"label": "USD/CAD", "unit": "CAD per USD", "path": "exchange-rates/main/data/daily.csv",
                "filter": ("Country", "Canada"), "value": "Exchange rate", "weekly_move_pct": 1.5,
                # H.10 is published weekly, so a 7-10 day lag is normal
                "stale_after_days": 10},
    "wti": {"label": "WTI crude", "unit": "USD/bbl", "path": "oil-prices/main/data/wti-daily.csv",
            "value": "Price", "weekly_move_pct": 8.0},
    "brent": {"label": "Brent crude", "unit": "USD/bbl", "path": "oil-prices/main/data/brent-daily.csv",
              "value": "Price", "weekly_move_pct": 8.0},
    "henry_hub": {"label": "Henry Hub gas", "unit": "USD/MMBtu", "path": "natural-gas/main/data/daily.csv",
                  "value": "Price", "weekly_move_pct": 15.0},
}

# Derived KPI: oil priced in Canadian dollars, the number a Canadian producer or budget cares about.
DERIVED = {"wti_cad": {"label": "WTI in CAD", "unit": "CAD/bbl", "weekly_move_pct": 8.0}}

ZSCORE_WINDOW = 60          # trading days used as the "normal" baseline for daily moves
ZSCORE_THRESHOLD = 3.0      # |z| at or above this is an anomaly alert
VOL_WINDOW = 20             # trading days for realised volatility
YEAR_WINDOW = 252           # trading days in the 52-week high/low test
DEBOUNCE_DAYS = 20          # a new 52-week high/low re-alerts only after this many quiet days
MAX_FILL_DAYS = 3           # forward-fill holiday gaps up to this many business days
STALE_AFTER_DAYS = 7        # data-freshness alert if the latest point is older than this (per-series override)
BACKTEST_START = "2024-01-01"
