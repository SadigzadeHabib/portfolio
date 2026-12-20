"""Write the run's data-quality report as JSON, Markdown, HTML and a chart."""
from __future__ import annotations

import html
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402

from . import config  # noqa: E402

INK, MUTED, ACCENT, LINE, BG = "#252B32", "#68717B", "#364C63", "#D9DEE3", "#FDFCFA"
SOFT = "#9AAABB"


def _fmt(n) -> str:
    return f"{n:,}"


def _pct(rate: float) -> str:
    return "<0.01%" if 0 < rate < 0.0001 else f"{rate:.2%}"


def chart(results, path) -> None:
    failed = sorted([r for r in results if r.rows_failed], key=lambda r: r.failure_rate)
    labels = [f"{r.check_id}  {r.description}" for r in failed]
    rates = [r.failure_rate * 100 for r in failed]
    colors = [ACCENT if r.severity == "critical" else SOFT for r in failed]

    fig, ax = plt.subplots(figsize=(10, 0.42 * len(failed) + 1.4), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    bars = ax.barh(labels, rates, color=colors, height=0.62)
    ax.set_xscale("log")
    for bar, r in zip(bars, failed):
        ax.text(bar.get_width() * 1.12, bar.get_y() + bar.get_height() / 2,
                f"{_fmt(r.rows_failed)} rows ({_pct(r.failure_rate)})",
                va="center", fontsize=8.5, color=INK)
    ax.set_xlim(min(rates) / 2, max(rates) * 12)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
    ax.set_xlabel("Share of table rows affected (log scale)", color=MUTED, fontsize=9)
    ax.set_title("Issues found in the raw Olist data, by rule", loc="left", color=INK,
                 fontsize=12, fontweight="bold", pad=12)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    ax.tick_params(axis="y", length=0, labelcolor=INK)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(LINE)
    ax.xaxis.grid(True, color=LINE, linewidth=0.6)
    ax.set_axisbelow(True)
    handles = [plt.Rectangle((0, 0), 1, 1, color=ACCENT), plt.Rectangle((0, 0), 1, 1, color=SOFT)]
    ax.legend(handles, ["Critical", "Warning"], frameon=False, loc="lower right", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


def write(run: dict, results, table_stats: dict) -> None:
    out = config.REPORT_DIR
    (out / "charts").mkdir(parents=True, exist_ok=True)
    chart(results, out / "charts" / "issues-by-rule.png")

    summary = dict(run, tables=table_stats, checks=[{
        "check_id": r.check_id, "table": r.table, "description": r.description,
        "severity": r.severity, "action": r.action, "rows_checked": r.rows_checked,
        "rows_failed": r.rows_failed, "failure_rate": round(r.failure_rate, 6)} for r in results])
    (out / "run_summary.json").write_text(json.dumps(summary, indent=2, default=str))
    (out / "data_quality_report.md").write_text(_markdown(run, results, table_stats))
    (out / "data_quality_report.html").write_text(_html(run, results, table_stats))


def _markdown(run, results, stats) -> str:
    lines = [
        "# Data-quality report: Olist e-commerce",
        "",
        f"Run `{run['run_id']}` · {run['finished_at']} · {run['runtime_seconds']:.1f}s · "
        f"quality gate **{run['gate']}**",
        "",
        f"- Raw rows read: **{_fmt(run['rows_raw'])}** across {len(stats)} tables",
        f"- Rows loaded to the warehouse: **{_fmt(run['rows_loaded'])}**",
        f"- Rows quarantined: **{_fmt(run['rows_quarantined'])}**; rows auto-fixed: "
        f"**{_fmt(run['rows_fixed'])}**; rows flagged: **{_fmt(run['rows_flagged'])}**",
        f"- Rules: **{run['checks_passed']} of {run['checks_total']} passed**",
        "",
        "## Tables",
        "",
        "| Table | Raw rows | Loaded rows | Quarantined | Flagged |",
        "|---|---:|---:|---:|---:|",
    ]
    for table, s in stats.items():
        lines.append(f"| {table} | {_fmt(s['raw'])} | {_fmt(s['loaded'])} | "
                     f"{_fmt(s['quarantined'])} | {_fmt(s['flagged'])} |")
    lines += ["", "## Rules", "", "| Rule | Table | Check | Severity | Action | Failed rows | Rate |",
              "|---|---|---|---|---|---:|---:|"]
    for r in results:
        lines.append(f"| {r.check_id} | {r.table} | {r.description} | {r.severity} | {r.action} | "
                     f"{_fmt(r.rows_failed)} | {_pct(r.failure_rate)} |")
    lines += ["", "![Issues by rule](charts/issues-by-rule.png)", ""]
    return "\n".join(lines)


def _html(run, results, stats) -> str:
    e = html.escape
    tiles = [
        ("Raw rows checked", _fmt(run["rows_raw"])),
        ("Rules passed", f"{run['checks_passed']} / {run['checks_total']}"),
        ("Rows quarantined", _fmt(run["rows_quarantined"])),
        ("Rows auto-fixed", _fmt(run["rows_fixed"])),
        ("Runtime", f"{run['runtime_seconds']:.1f} s"),
    ]
    tile_html = "".join(f'<div class="tile"><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in tiles)
    table_rows = "".join(
        f"<tr><td>{e(t)}</td><td>{_fmt(s['raw'])}</td><td>{_fmt(s['loaded'])}</td>"
        f"<td>{_fmt(s['quarantined'])}</td><td>{_fmt(s['flagged'])}</td></tr>" for t, s in stats.items())
    rule_rows = "".join(
        f'<tr class="{"ok" if r.passed else r.severity}"><td><code>{r.check_id}</code></td>'
        f"<td>{e(r.description)}</td><td>{e(r.table)}</td>"
        f'<td><span class="pill">{"Pass" if r.passed else e(r.severity.title())}</span></td>'
        f"<td>{e(r.action)}</td><td>{_fmt(r.rows_failed)}</td><td>{_pct(r.failure_rate)}</td></tr>"
        for r in results)
    gate_class = "pass" if run["gate"] == "PASSED" else "fail"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Data-quality report · Olist</title>
<style>
body{{margin:0;background:#F6F5F1;color:#252B32;font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1040px;margin:0 auto;padding:40px 24px}}
h1{{font-size:26px;margin:0 0 4px}} h2{{font-size:17px;margin:36px 0 12px}}
.meta{{color:#68717B;font-size:13px}} .gate{{display:inline-block;margin-left:8px;padding:2px 10px;border-radius:99px;font-weight:600;font-size:12px}}
.gate.pass{{background:#E5E9ED;color:#364C63}} .gate.fail{{background:#F3E1DE;color:#8A3B2F}}
.tiles{{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-top:24px}}
.tile{{background:#FDFCFA;border:1px solid #D9DEE3;border-radius:12px;padding:14px 16px}}
.tile span{{display:block;color:#68717B;font-size:12px}} .tile b{{font-size:22px;color:#364C63}}
table{{width:100%;border-collapse:collapse;background:#FDFCFA;border:1px solid #D9DEE3;border-radius:12px;overflow:hidden;font-size:13px}}
th,td{{padding:8px 12px;border-bottom:1px solid #EDEFF1;text-align:left}} th{{background:#EDEFF1;font-weight:600;color:#565E67}}
td:nth-last-child(-n+2),th:nth-last-child(-n+2){{text-align:right}}
.pill{{padding:1px 8px;border-radius:99px;font-size:11px;font-weight:600;background:#E5E9ED;color:#364C63}}
tr.warning .pill{{background:#F4ECDD;color:#7A5A1E}} tr.critical .pill{{background:#F3E1DE;color:#8A3B2F}}
img{{width:100%;border:1px solid #D9DEE3;border-radius:12px;margin-top:8px}}
code{{font-size:12px;color:#364C63}}
</style></head><body><main>
<h1>Data-quality report: Olist e-commerce</h1>
<div class="meta">Run {e(run['run_id'])} · finished {e(run['finished_at'])} · source: official Olist dataset (MIT)
<span class="gate {gate_class}">Quality gate {e(run['gate'])}</span></div>
<div class="tiles">{tile_html}</div>
<h2>Tables</h2>
<table><tr><th>Table</th><th>Raw rows</th><th>Loaded rows</th><th>Quarantined</th><th>Flagged</th></tr>{table_rows}</table>
<h2>Issues by rule</h2>
<img src="charts/issues-by-rule.png" alt="Bar chart of the share of rows affected by each failing rule">
<h2>All {run['checks_total']} rules</h2>
<table><tr><th>Rule</th><th>Check</th><th>Table</th><th>Result</th><th>Action</th><th>Failed rows</th><th>Rate</th></tr>{rule_rows}</table>
</main></body></html>
"""
