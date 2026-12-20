"""Load clean tables, the quarantine and the check log into a SQLite warehouse."""
from __future__ import annotations

import sqlite3
from dataclasses import asdict

import pandas as pd

from . import config

ORDER_SUMMARY_VIEW = """
CREATE VIEW v_order_summary AS
SELECT o.order_id,
       o.order_status,
       date(o.order_purchase_timestamp)              AS purchase_date,
       c.customer_state,
       COUNT(i.order_item_id)                        AS items,
       ROUND(SUM(i.price), 2)                        AS item_revenue,
       ROUND(SUM(i.freight_value), 2)                AS freight,
       o.dq_flags,
       CASE WHEN o.dq_flags = '' THEN 1 ELSE 0 END   AS is_trusted
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
LEFT JOIN order_items i ON i.order_id = o.order_id
GROUP BY o.order_id;
"""

LOAD_ORDER = ["customers", "sellers", "products", "geolocation", "orders",
              "order_items", "payments", "reviews"]


def load(clean: dict[str, pd.DataFrame], quarantine: pd.DataFrame, results, run: dict) -> None:
    config.WAREHOUSE.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(config.WAREHOUSE) as con:
        con.execute("DROP VIEW IF EXISTS v_order_summary")
        for table in LOAD_ORDER:
            clean[table].to_sql(table, con, if_exists="replace", index=False)
        con.execute("CREATE INDEX IF NOT EXISTS ix_items_order ON order_items(order_id)")
        con.execute("CREATE INDEX IF NOT EXISTS ix_orders_customer ON orders(customer_id)")
        con.executescript(ORDER_SUMMARY_VIEW)
        quarantine.to_sql("dq_quarantine", con, if_exists="replace", index=False)

        log = pd.DataFrame([asdict(r) for r in results])
        log.insert(0, "run_id", run["run_id"])
        log.to_sql("dq_check_log", con, if_exists="append", index=False)
        pd.DataFrame([{k: v for k, v in run.items() if not isinstance(v, (dict, list))}]) \
            .to_sql("dq_pipeline_runs", con, if_exists="append", index=False)
