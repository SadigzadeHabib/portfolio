# Market KPI Monitor & Alerts (CAD, oil, natural gas)

A scheduled Python job that pulls daily **USD/CAD, WTI, Brent and Henry Hub natural gas** prices from public sources, computes a KPI table (period changes, 52-week range, volatility), runs alert rules, writes a one-page brief and posts the alerts to Slack or Teams. The same rule code runs a backtest, so every threshold can be tuned against history before it pages anyone.

![Brief screenshot](reports/charts/brief-screenshot.png)

## Results from the latest run

From [`reports/run_summary.json`](reports/run_summary.json) and [`reports/alert_history.csv`](reports/alert_history.csv), produced by `python run_monitor.py` with data to 2026-12-15.

| Measure | Result |
|---|---|
| KPIs tracked | **5 series** (4 sourced + WTI converted to CAD) × 10 measures each |
| Alert rules | 4 market rules + a per-series data-freshness check |
| Backtest, Jan 2024 – Dec 2026 | **298 alerts**: 71 in 2024, 81 in 2025, 146 in 2026 (oil volatility roughly doubled) |
| January 2026 gas spike | First **high** alert on **20 Jan 2026** at $4.00, three trading days before Henry Hub peaked at **$30.72** on 23 Jan |
| Noise control | a weekly-move alert fires once per shock, and 52-week highs/lows only re-alert after 20 quiet days, which cut backtest alerts from 403 to 298 |
| Runtime | **~3 s** including download |
| Tests | 7 unit tests on synthetic series with known answers |

![Last 12 months with alerts](reports/charts/series-with-alerts.png)

![Alerts per month](reports/charts/alerts-per-month.png)

## KPIs and rules

**KPIs** (`monitor/signals.py`): latest value, 1-day / 1-week / 1-month / year-to-date change, 52-week high, low and position in range, 20-day annualised volatility, and a daily-move z-score.

| Rule | Severity | Fires when |
|---|---|---|
| `anomaly` | high | today's move is ≥ 3 standard deviations from the previous 60 trading days (today excluded, no look-ahead) |
| `weekly_move` | medium | the 5-day change crosses the series limit: ±1.5% USD/CAD, ±8% oil, ±15% gas (first day only) |
| `52w_high` / `52w_low` | info | a new 52-week extreme, debounced for 20 trading days |
| `stale_data` | high | a source stops updating: 7 days, or 10 for the weekly Fed H.10 FX release |

Every threshold is in `monitor/config.py`.

## How it runs

```
GitHub Actions cron (weekdays 08:00 Toronto)
  └─ run_monitor.py
       ├─ fetch.py    download 4 CSVs, align to one business-day calendar (fills holiday gaps up to 3 days)
       ├─ signals.py  KPI table + alert history (vectorised: today and the backtest share one code path)
       ├─ report.py   latest_brief.html / .md, kpi_snapshot.csv, alert_history.csv, charts
       └─ notify.py   posts the digest to ALERT_WEBHOOK_URL (Slack/Teams/Discord) when the secret is set
```

To get alerts in a chat channel, add a repository secret named `ALERT_WEBHOOK_URL` with an incoming-webhook URL. Without it the job still writes the brief and uploads it as a build artifact.

## Run it

```bash
cd projects/market-kpi-monitor
pip install -r requirements.txt
python run_monitor.py               # --offline reuses the last download
python -m pytest -q tests
```

## Data

- Exchange rates: Federal Reserve H.10 release via [datasets/exchange-rates](https://github.com/datasets/exchange-rates), Public Domain Dedication and License (PDDL)
- Crude oil (WTI, Brent) and Henry Hub gas spot prices: U.S. Energy Information Administration via [datasets/oil-prices](https://github.com/datasets/oil-prices) and [datasets/natural-gas](https://github.com/datasets/natural-gas), public domain

One EIA print (WTI at −$36.98 on 2020-04-20) is excluded because percentage returns on a negative price are meaningless.

**Stack:** Python, pandas, NumPy, matplotlib, pytest, GitHub Actions, webhooks
