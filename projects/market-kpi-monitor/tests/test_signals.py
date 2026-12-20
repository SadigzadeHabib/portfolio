"""Rule tests on synthetic series with known answers."""
import numpy as np
import pandas as pd

from monitor import config, notify, signals


def flat_panel(n=300, shock_day=None, shock=0.0):
    days = pd.bdate_range("2024-01-01", periods=n)
    rng = np.random.default_rng(0)
    base = {k: 100 * np.cumprod(1 + rng.normal(0, 0.001, n)) for k in config.SERIES}
    panel = pd.DataFrame(base, index=days)
    if shock_day is not None:
        panel.iloc[shock_day:, panel.columns.get_loc("wti")] *= 1 + shock
    panel["wti_cad"] = panel.wti * panel.usd_cad
    return panel


def rules_for(history, series):
    return set(history[history.series == series].rule)


def test_one_day_shock_raises_anomaly_and_weekly_move():
    h = signals.alert_history(flat_panel(shock_day=280, shock=0.10))
    hits = h[(h.series == "wti") & (pd.to_datetime(h.date) == pd.bdate_range("2024-01-01", periods=300)[280])]
    assert {"anomaly", "weekly_move", "52w_high"} <= set(hits.rule)


def test_weekly_move_alerts_once_per_shock():
    h = signals.alert_history(flat_panel(shock_day=280, shock=0.10))
    assert (h[(h.series == "wti") & (h.rule == "weekly_move")]).shape[0] == 1


def test_quiet_market_rarely_alerts():
    # Gaussian noise crosses |z| >= 3 about 0.3% of the time; the rule must not be noisier.
    h = signals.alert_history(flat_panel(n=1000))
    anomalies = h[(h.series == "usd_cad") & (h.rule == "anomaly")]
    assert len(anomalies) <= 0.01 * 1000


def test_zscore_has_no_lookahead():
    s = pd.Series(np.r_[np.ones(100), 2.0], index=pd.bdate_range("2024-01-01", periods=101))
    z_before = signals.zscores(s.iloc[:100])
    assert z_before.iloc[-1] == signals.zscores(s).iloc[99] or np.isnan(z_before.iloc[-1])


def test_kpi_changes():
    panel = flat_panel()
    k = signals.kpi_table(panel, panel.index[-1])
    wti = panel.wti
    assert np.isclose(k.loc["wti", "chg_1w_pct"], (wti.iloc[-1] / wti.iloc[-6] - 1) * 100)
    assert 0 <= k.loc["wti", "range_position_pct"] <= 100


def test_freshness_uses_per_series_limit():
    today = pd.Timestamp("2026-12-20")
    last = {"usd_cad": pd.Timestamp("2026-12-11"), "wti": pd.Timestamp("2026-12-11")}
    stale = {a["series"] for a in signals.freshness_alerts(last, today)}
    assert stale == {"wti"}


def test_digest_without_webhook_is_not_sent(monkeypatch):
    monkeypatch.delenv("ALERT_WEBHOOK_URL", raising=False)
    assert notify.send("hello") is False
    assert "no alerts" in notify.digest("2026-12-15", pd.DataFrame())
