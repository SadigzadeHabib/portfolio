"""Run the Olist data-quality pipeline end to end.

    python run_pipeline.py            # use cached raw files if present
    python run_pipeline.py --refresh  # re-download the source files

Exit code 1 means the quality gate failed, so a scheduler or CI job can stop downstream work.
"""
from __future__ import annotations

import argparse
import sys
import time
import uuid
from datetime import datetime, timezone

from dq import checks, clean, config, extract, load, report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--refresh", action="store_true", help="re-download the raw files")
    args = parser.parse_args(argv)

    started = time.perf_counter()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]
    print(f"[{run_id}] extract")
    manifest = extract.download(refresh=args.refresh)
    raw = extract.read_all()

    print(f"[{run_id}] validate: {len(checks.CHECKS)} rules")
    results, masks = checks.run_checks(raw)

    print(f"[{run_id}] clean")
    tidy, quarantine = clean.apply(raw, masks)

    tables = [t for t in config.SOURCES if t != "category_translation"]
    q_counts = quarantine.table_name.value_counts()
    stats = {t: {"raw": len(raw[t]), "loaded": len(tidy[t]),
                 "quarantined": int(q_counts.get(t, 0)),
                 "flagged": int((tidy[t].get("dq_flags", "") != "").sum())
                 if "dq_flags" in tidy[t] else 0} for t in tables}

    critical_rates = [r.failure_rate for r in results if r.severity == "critical"]
    gate = "PASSED" if max(critical_rates, default=0) <= config.MAX_CRITICAL_FAILURE_RATE else "FAILED"
    run = {
        "run_id": run_id,
        "finished_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "rows_raw": sum(s["raw"] for s in stats.values()),
        "rows_loaded": sum(s["loaded"] for s in stats.values()),
        "rows_quarantined": len(quarantine),
        "rows_fixed": sum(r.rows_failed for r in results if r.action == "fix"),
        "rows_flagged": sum(s["flagged"] for s in stats.values()),
        "checks_total": len(results),
        "checks_passed": sum(r.passed for r in results),
        "gate": gate,
        "source_files": manifest,
    }

    print(f"[{run_id}] load -> {config.WAREHOUSE.relative_to(config.PROJECT_DIR)}")
    run["runtime_seconds"] = round(time.perf_counter() - started, 1)
    load.load(tidy, quarantine, results, run)
    run["runtime_seconds"] = round(time.perf_counter() - started, 1)
    report.write(run, results, stats)

    print(f"[{run_id}] {run['checks_passed']}/{run['checks_total']} rules passed, "
          f"{run['rows_quarantined']:,} rows quarantined, {run['rows_fixed']:,} fixed, "
          f"{run['rows_flagged']:,} flagged, gate {gate}, {run['runtime_seconds']}s")
    return 0 if gate == "PASSED" else 1


if __name__ == "__main__":
    sys.exit(main())
