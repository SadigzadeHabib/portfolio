"""KPI calculations and alert rules, vectorised so the same code serves today and the backtest."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config

SEVERITY = {"anomaly": "high", "weekly_move": "medium", "52w_high": "info", "52w_low": "info",
            "stale_data": "high"}


def all_specs() -> dict:
    return {**config.SERIES, **config.DERIVED}


def kpi_table(panel: pd.DataFrame, as_of: pd.Timestamp) -> pd.DataFrame:
    """One row per series: level, period changes, 52-week range and volatility on `as_of`."""
    rows = []
    hist = panel.loc[:as_of]
    for key, spec in all_specs().items():
        s = hist[key].dropna()
        last = s.iloc[-1]
        ret = s.pct_change()
        year = s.iloc[-config.YEAR_WINDOW:]
        ytd_base = s[s.index < pd.Timestamp(as_of.year, 1, 1)]
        rows.append({
            "series": key, "label": spec["label"], "unit": spec["unit"], "value": last,
            "chg_1d_pct": _pct(s, 1), "chg_1w_pct": _pct(s, 5), "chg_1m_pct": _pct(s, 21),
            "chg_ytd_pct": (last / ytd_base.iloc[-1] - 1) * 100 if len(ytd_base) else np.nan,
            "high_52w": year.max(), "low_52w": year.min(),
            "range_position_pct": (last - year.min()) / (year.max() - year.min()) * 100,
            "vol_20d_ann_pct": ret.iloc[-config.VOL_WINDOW:].std() * np.sqrt(252) * 100,
            "zscore_1d": zscores(s).iloc[-1],
        })
    return pd.DataFrame(rows).set_index("series")


def _pct(s: pd.Series, periods: int) -> float:
    return (s.iloc[-1] / s.iloc[-1 - periods] - 1) * 100 if len(s) > periods else np.nan


def zscores(s: pd.Series) -> pd.Series:
    """Today's return measured against the trailing window (today excluded, so no look-ahead)."""
    ret = s.pct_change()
    base = ret.shift(1).rolling(config.ZSCORE_WINDOW, min_periods=config.ZSCORE_WINDOW // 2)
    return (ret - base.mean()) / base.std()


def alert_history(panel: pd.DataFrame, start=None) -> pd.DataFrame:
    """Every alert each rule would have raised on each business day since `start`."""
    events = []
    for key, spec in all_specs().items():
        s = panel[key].dropna()
        z = zscores(s)
        weekly = s.pct_change(5) * 100
        crossed = weekly.abs() >= spec["weekly_move_pct"]
        prior_max = s.shift(1).rolling(config.YEAR_WINDOW).max()
        prior_min = s.shift(1).rolling(config.YEAR_WINDOW).min()
        rules = {
            "anomaly": (z.abs() >= config.ZSCORE_THRESHOLD,
                        lambda d: f"{spec['label']} moved {s.pct_change()[d] * 100:+.2f}% in a day "
                                  f"(z = {z[d]:+.1f} vs the last {config.ZSCORE_WINDOW} days)"),
            # only the first day a weekly move crosses the line, so one shock = one alert
            "weekly_move": (crossed & ~crossed.shift(1, fill_value=False),
                            lambda d: f"{spec['label']} is {weekly[d]:+.1f}% over 5 trading days "
                                      f"(limit ±{spec['weekly_move_pct']}%)"),
            "52w_high": (_first_in(s > prior_max, config.DEBOUNCE_DAYS), lambda d: f"{spec['label']} set a 52-week high at {s[d]:,.2f}"),
            "52w_low": (_first_in(s < prior_min, config.DEBOUNCE_DAYS), lambda d: f"{spec['label']} set a 52-week low at {s[d]:,.2f}"),
        }
        for rule, (mask, message) in rules.items():
            mask = mask.fillna(False)
            if start is not None:
                mask = mask[mask.index >= pd.Timestamp(start)]
            for day in mask[mask].index:
                events.append({"date": day.date(), "series": key, "rule": rule,
                               "severity": SEVERITY[rule], "value": round(float(s[day]), 4),
                               "message": message(day)})
    cols = ["date", "series", "rule", "severity", "value", "message"]
    return pd.DataFrame(events, columns=cols).sort_values(["date", "series"]).reset_index(drop=True)


def _first_in(hit: pd.Series, days: int) -> pd.Series:
    """Keep a hit only if the same rule did not fire in the previous `days` trading days."""
    hit = hit.fillna(False)
    recent = hit.shift(1, fill_value=False).astype(int).rolling(days, min_periods=1).max().astype(bool)
    return hit & ~recent


def freshness_alerts(last_obs: dict, today: pd.Timestamp) -> list[dict]:
    out = []
    for key, seen in last_obs.items():
        age = (today.normalize() - seen.normalize()).days
        if age > config.SERIES[key].get("stale_after_days", config.STALE_AFTER_DAYS):
            out.append({"date": today.date(), "series": key, "rule": "stale_data", "severity": "high",
                        "value": np.nan, "message": f"{all_specs()[key]['label']} has no new data for "
                                                   f"{age} days (last {seen.date()})"})
    return out
