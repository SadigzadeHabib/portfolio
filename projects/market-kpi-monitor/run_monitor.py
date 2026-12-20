"""Run the market KPI monitor once (built to be called by a scheduler).

    python run_monitor.py             # fetch fresh data, write the brief, post alerts if a webhook is set
    python run_monitor.py --offline   # reuse the last downloaded files
"""
from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime, timezone

import pandas as pd

from monitor import config, fetch, notify, report, signals

LOOKBACK_DAYS = 5


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--offline", action="store_true", help="reuse cached files in data/")
    args = parser.parse_args(argv)

    started = time.perf_counter()
    panel, last_obs = fetch.load_panel(offline=args.offline)
    as_of = panel.dropna(how="all").index[-1]

    kpis = signals.kpi_table(panel, as_of)
    history = signals.alert_history(panel, start=config.BACKTEST_START)
    window_start = panel.index[-LOOKBACK_DAYS]
    recent = history[pd.to_datetime(history.date) >= window_start]
    stale = signals.freshness_alerts(last_obs, pd.Timestamp.now(tz="UTC").tz_localize(None))
    if stale:
        recent = pd.concat([recent, pd.DataFrame(stale)], ignore_index=True)

    report.chart_series(panel, history, as_of, config.REPORT_DIR / "charts" / "series-with-alerts.png")
    report.chart_monthly(history, config.REPORT_DIR / "charts" / "alerts-per-month.png")
    run = {
        "as_of": as_of.date(),
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "series": list(signals.all_specs()),
        "business_days": len(panel),
        "recent_alerts": len(recent),
        "lookback_days": LOOKBACK_DAYS,
        "backtest_alerts": len(history),
        "last_observation": {k: v.date() for k, v in last_obs.items()},
    }
    run["runtime_seconds"] = round(time.perf_counter() - started, 1)
    report.write(as_of, kpis, recent, history, last_obs, run)

    text = notify.digest(as_of.date(), recent)
    print(text)
    sent = notify.send(text)
    print("webhook: sent" if sent else "webhook: not configured (set ALERT_WEBHOOK_URL to post alerts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
