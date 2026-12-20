# Automated Data-Quality Pipeline (Olist e-commerce)

A Python pipeline that pulls the raw Olist marketplace data, runs **41 declarative data-quality rules** across 8 tables, quarantines or repairs bad rows, loads a clean SQLite warehouse, and publishes a data-quality report. It exits non-zero when critical rules fail, so a scheduler or CI job can stop bad data before it reaches a dashboard.

![Report screenshot](reports/charts/report-screenshot.png)

## Results from the latest run

All numbers come from [`reports/run_summary.json`](reports/run_summary.json), produced by `python run_pipeline.py`.

| Measure | Result |
|---|---|
| Raw rows validated | **1,550,851** across 8 tables |
| Rules | **41** (20 found issues, 21 clean) |
| Rows quarantined (unusable) | **51**: 42 coordinates outside Brazil, 9 zero-value or unknown-type payments |
| Fixes applied | **360,965**, e.g. 261,831 duplicate geolocation rows removed, 25,022 zip codes re-padded |
| Rows flagged for analysts | **3,178** (kept, tagged in a `dq_flags` column) |
| Customer → geolocation join coverage | **75.6% → 99.7%** after restoring leading zeros on zip prefixes |
| Orders that pass every rule | **98,151 of 99,441 (98.7%)**, exposed as `is_trusted` in `v_order_summary` |
| Runtime | **8.9 s** on cached files, ~15 s including the 120 MB download |
| Tests | 15 unit tests (`pytest`) |

What the rules caught in the real data:

- **Broken join keys:** 24% of customer and 33% of seller zip prefixes had lost their leading zero, so a quarter of customers silently dropped out of any map or regional join.
- **Timeline errors:** 166 orders handed to the carrier *before* they were purchased, 23 delivered before they shipped, 8 "delivered" with no delivery date.
- **Money that doesn't reconcile:** 312 orders where payments differ from items + freight by more than R$1.
- **Reference-data gaps:** 610 products with no category and 2 categories missing from the official translation file.
- **Messy free text:** seller cities such as `sao paulo / sao paulo`, `sbc/sp`, an e-mail address and a phone number, normalised or nulled.

![Issues by rule](reports/charts/issues-by-rule.png)

## How it works

```
extract ──► validate ──► clean ──► load ──► report
 download     41 rules    quarantine  SQLite     HTML / Markdown / JSON
 + sha256     (masks)     fix / flag  warehouse  + chart, exit code
```

| Step | Module | What it does |
|---|---|---|
| Extract | `dq/extract.py` | Downloads the 9 CSVs from the official repo with retries, records size and SHA-256 in a manifest, enforces a schema contract, parses timestamps, keeps IDs and zip codes as strings. |
| Validate | `dq/checks.py` | Each rule is one line in a rule book: id, table, severity, action and a function returning the failing rows. Keys, foreign keys, allowed values, ranges, timeline order, cross-table reconciliation. |
| Clean | `dq/clean.py` | `quarantine` rows move to `dq_quarantine` with the failed rule ids; `flag` rows get `dq_flags`; `fix` rules repair data (zip padding, city normalisation, category translation, geolocation dedupe to one centroid per zip). |
| Load | `dq/load.py` | Writes clean tables, indexes, the `v_order_summary` view, the quarantine and an append-only check log (`dq_check_log`, `dq_pipeline_runs`) for trend tracking. |
| Report | `dq/report.py` | Writes `reports/data_quality_report.html`, `.md`, `run_summary.json` and the chart. |

Thresholds (reconciliation tolerance, maximum critical failure rate, extra translations) live in `dq/config.py`.

## Run it

```bash
cd projects/olist-data-quality-pipeline
pip install -r requirements.txt
python run_pipeline.py          # add --refresh to re-download
python -m pytest -q tests
```

It also runs every Monday at 08:00 Toronto time and on every change, via [`.github/workflows/automation-projects.yml`](../../.github/workflows/automation-projects.yml); the report is attached to each run as an artifact.

## Data

[Olist Brazilian e-commerce dataset](https://github.com/olist/work-at-olist-data), published by Olist under the MIT licence. Raw files are downloaded at run time and are not stored in this repo.

**Stack:** Python, pandas, SQLite, matplotlib, pytest, GitHub Actions
