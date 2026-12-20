"""Write the brief (Markdown + HTML), the alert log and the charts."""
from __future__ import annotations

import html
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from . import config, signals  # noqa: E402

INK, MUTED, ACCENT, LINE, BG = "#252B32", "#68717B", "#364C63", "#D9DEE3", "#FDFCFA"
HIGH, MEDIUM = "#B4432F", "#C28A1E"


def _style(ax):
    ax.set_facecolor(BG)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(LINE)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.yaxis.grid(True, color=LINE, linewidth=0.6)
    ax.set_axisbelow(True)


def chart_series(panel, history, as_of, path):
    specs = signals.all_specs()
    start = as_of - pd.DateOffset(months=12)
    fig, axes = plt.subplots(len(specs), 1, figsize=(10, 2.0 * len(specs)), dpi=150, sharex=True)
    fig.patch.set_facecolor(BG)
    for ax, (key, spec) in zip(axes, specs.items()):
        s = panel.loc[start:as_of, key].dropna()
        _style(ax)
        ax.plot(s.index, s.values, color=ACCENT, linewidth=1.6)
        hits = history[(history.series == key) & (pd.to_datetime(history.date) >= start)]
        for sev, color in (("medium", MEDIUM), ("high", HIGH)):
            h = hits[hits.severity == sev]
            d = pd.to_datetime(h.date)
            ax.scatter(d, s.reindex(d).values, s=26, color=color, zorder=3,
                       edgecolor=BG, linewidth=1.2)
        ax.set_title(f"{spec['label']}  ·  {spec['unit']}", loc="left", fontsize=9.5, color=INK, pad=4)
        ax.annotate(f"{s.iloc[-1]:,.2f}", (s.index[-1], s.iloc[-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=8.5, color=INK)
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    handles = [plt.Line2D([], [], color=ACCENT, linewidth=1.6),
               plt.Line2D([], [], marker="o", linestyle="", color=HIGH, markersize=6),
               plt.Line2D([], [], marker="o", linestyle="", color=MEDIUM, markersize=6)]
    fig.legend(handles, ["Price", "High alert (daily anomaly)", "Medium alert (weekly move)"],
               loc="upper right", ncol=3, frameon=False, fontsize=8.5)
    fig.suptitle(f"Last 12 months to {as_of.date()}, with alerts the rules raised",
                 x=0.01, ha="left", fontsize=12, fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.965))
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


def chart_monthly(history, path):
    monthly = pd.to_datetime(history.date).dt.to_period("M").value_counts().sort_index()
    idx = pd.period_range(monthly.index.min(), monthly.index.max(), freq="M")
    monthly = monthly.reindex(idx, fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 3.2), dpi=150)
    fig.patch.set_facecolor(BG)
    _style(ax)
    ax.bar(monthly.index.to_timestamp(), monthly.values, width=20, color=ACCENT)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set_ylabel("Alerts", color=MUTED, fontsize=9)
    ax.set_title(f"Alerts per month since {config.BACKTEST_START[:4]} (backtest of the same rules)",
                 loc="left", fontsize=12, fontweight="bold", color=INK)
    fig.tight_layout()
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


def write(as_of, kpis, recent, history, last_obs, run) -> None:
    out = config.REPORT_DIR
    (out / "charts").mkdir(parents=True, exist_ok=True)
    history.to_csv(out / "alert_history.csv", index=False)
    kpis.round(4).to_csv(out / "kpi_snapshot.csv")
    (out / "run_summary.json").write_text(json.dumps(run, indent=2, default=str))
    (out / "latest_brief.md").write_text(_markdown(as_of, kpis, recent, history, last_obs, run))
    (out / "latest_brief.html").write_text(_html(as_of, kpis, recent, history, last_obs, run))


def _fmt_pct(v):
    return "–" if pd.isna(v) else f"{v:+.1f}%"


def _backtest(history):
    t = history.assign(year=history.date.astype(str).str[:4]).pivot_table(
        index="year", columns="rule", values="series", aggfunc="count", fill_value=0)
    t["total"] = t.sum(axis=1)
    return t


def _markdown(as_of, kpis, recent, history, last_obs, run):
    lines = [f"# Market KPI brief, {as_of.date()}", "",
             f"Generated {run['generated_at']} in {run['runtime_seconds']}s · "
             f"{len(recent)} alert(s) in the last {run['lookback_days']} trading days", "",
             "| KPI | Value | 1D | 1W | 1M | YTD | 52w position | 20d vol (ann.) |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k in kpis.itertuples():
        lines.append(f"| {k.label} ({k.unit}) | {k.value:,.2f} | {_fmt_pct(k.chg_1d_pct)} | "
                     f"{_fmt_pct(k.chg_1w_pct)} | {_fmt_pct(k.chg_1m_pct)} | {_fmt_pct(k.chg_ytd_pct)} | "
                     f"{k.range_position_pct:.0f}% | {k.vol_20d_ann_pct:.1f}% |")
    lines += ["", "## Recent alerts", ""]
    lines += [f"- **{a.severity}** {a.date}: {a.message}" for a in recent.itertuples()] or ["- None"]
    lines += ["", "## Data freshness", ""]
    lines += [f"- {signals.all_specs()[k]['label']}: last observation {v.date()}" for k, v in last_obs.items()]
    bt = _backtest(history)
    lines += ["", f"## Backtest since {config.BACKTEST_START}", "",
              "| Year | " + " | ".join(bt.columns) + " |", "|---|" + "---:|" * len(bt.columns)]
    lines += [f"| {y} | " + " | ".join(str(v) for v in row) + " |" for y, row in bt.iterrows()]
    lines += ["", "![Series](charts/series-with-alerts.png)", "", "![Alerts per month](charts/alerts-per-month.png)", ""]
    return "\n".join(lines)


def _html(as_of, kpis, recent, history, last_obs, run):
    e = html.escape

    def cls(v):
        return "" if pd.isna(v) or abs(v) < 0.05 else ("up" if v > 0 else "down")

    kpi_rows = "".join(
        f"<tr><td><b>{e(k.label)}</b><small>{e(k.unit)}</small></td><td>{k.value:,.2f}</td>"
        + "".join(f'<td class="{cls(v)}">{_fmt_pct(v)}</td>'
                  for v in (k.chg_1d_pct, k.chg_1w_pct, k.chg_1m_pct, k.chg_ytd_pct))
        + f'<td><div class="bar"><i style="left:{k.range_position_pct:.0f}%"></i></div></td>'
        f"<td>{k.vol_20d_ann_pct:.1f}%</td></tr>" for k in kpis.itertuples())
    alert_rows = "".join(
        f'<li class="{a.severity}"><span class="pill">{e(a.severity)}</span><time>{a.date}</time>{e(a.message)}</li>'
        for a in recent.itertuples()) or "<li>No alerts.</li>"
    fresh = " · ".join(f"{e(signals.all_specs()[k]['label'])} {v.date()}" for k, v in last_obs.items())
    bt = _backtest(history)
    bt_head = "".join(f"<th>{e(c)}</th>" for c in bt.columns)
    bt_rows = "".join(f"<tr><td>{y}</td>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>"
                      for y, row in bt.iterrows())
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Market KPI brief · {as_of.date()}</title>
<style>
body{{margin:0;background:#F6F5F1;color:#252B32;font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1040px;margin:0 auto;padding:40px 24px}}
h1{{font-size:26px;margin:0 0 4px}} h2{{font-size:17px;margin:34px 0 12px}} .meta{{color:#68717B;font-size:13px}}
table{{width:100%;border-collapse:collapse;background:#FDFCFA;border:1px solid #D9DEE3;font-size:13px}}
th,td{{padding:9px 12px;border-bottom:1px solid #EDEFF1;text-align:right}} th{{background:#EDEFF1;color:#565E67;font-weight:600}}
td:first-child,th:first-child{{text-align:left}} td small{{display:block;color:#68717B;font-size:11px}}
.up{{color:#364C63;font-weight:600}} .down{{color:#8A3B2F;font-weight:600}}
.bar{{position:relative;height:6px;background:#E5E9ED;border-radius:99px;min-width:90px}}
.bar i{{position:absolute;top:-3px;width:4px;height:12px;margin-left:-2px;background:#364C63;border-radius:2px}}
ul{{list-style:none;padding:0;margin:0;background:#FDFCFA;border:1px solid #D9DEE3}}
li{{padding:10px 14px;border-bottom:1px solid #EDEFF1;font-size:14px}} li time{{color:#68717B;margin-right:10px;font-size:12px}}
.pill{{display:inline-block;width:58px;text-align:center;margin-right:10px;padding:1px 0;border-radius:99px;font-size:11px;font-weight:600;text-transform:uppercase}}
li.high .pill{{background:#F3E1DE;color:#8A3B2F}} li.medium .pill{{background:#F4ECDD;color:#7A5A1E}} li.info .pill{{background:#E5E9ED;color:#364C63}}
img{{width:100%;border:1px solid #D9DEE3;margin-top:6px}}
</style></head><body><main>
<h1>Market KPI brief, {as_of.date()}</h1>
<div class="meta">Generated {e(run['generated_at'])} · {len(recent)} alert(s) in the last {run['lookback_days']} trading days · data as of: {fresh}</div>
<h2>KPIs</h2>
<table><tr><th>KPI</th><th>Value</th><th>1D</th><th>1W</th><th>1M</th><th>YTD</th><th>52-week range</th><th>20d vol</th></tr>{kpi_rows}</table>
<h2>Recent alerts</h2><ul>{alert_rows}</ul>
<h2>Last 12 months</h2><img src="charts/series-with-alerts.png" alt="Five line charts of the monitored series with alert markers">
<h2>Backtest since {config.BACKTEST_START}</h2>
<table><tr><th>Year</th>{bt_head}</tr>{bt_rows}</table>
<img src="charts/alerts-per-month.png" alt="Bar chart of alerts per month">
</main></body></html>
"""
