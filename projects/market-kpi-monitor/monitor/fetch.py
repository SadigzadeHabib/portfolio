"""Download each series and align them on one business-day calendar."""
from __future__ import annotations

import time
import urllib.request

import pandas as pd

from . import config


def _download(path: str, retries: int = 3) -> str:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    target = config.DATA_DIR / path.replace("/", "_")
    for attempt in range(1, retries + 1):
        try:
            urllib.request.urlretrieve(config.RAW.format(path=path), target)
            return target
        except OSError:
            if attempt == retries:
                raise
            time.sleep(2 ** attempt)


def load_series(key: str, spec: dict, offline: bool = False) -> pd.Series:
    path = config.DATA_DIR / spec["path"].replace("/", "_")
    if not offline or not path.exists():
        path = _download(spec["path"])
    df = pd.read_csv(path, parse_dates=["Date"])
    if "filter" in spec:
        column, value = spec["filter"]
        df = df[df[column] == value]
    s = pd.to_numeric(df.set_index("Date")[spec["value"]], errors="coerce").dropna()
    s = s[s > 0]  # EIA publishes a negative WTI print (2020-04-20); returns on it are meaningless
    return s[~s.index.duplicated(keep="last")].sort_index().rename(key)


def load_panel(offline: bool = False) -> tuple[pd.DataFrame, dict]:
    """Return a business-day panel of all series plus the last real observation date of each."""
    raw = {k: load_series(k, spec, offline) for k, spec in config.SERIES.items()}
    last_obs = {k: s.index.max() for k, s in raw.items()}
    start = max(s.index.min() for s in raw.values())
    end = max(last_obs.values())
    days = pd.bdate_range(start, end)
    panel = pd.DataFrame({k: s.reindex(days).ffill(limit=config.MAX_FILL_DAYS) for k, s in raw.items()})
    panel["wti_cad"] = panel.wti * panel.usd_cad
    return panel, last_obs
