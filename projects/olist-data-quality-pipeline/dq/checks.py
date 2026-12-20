"""Declarative data-quality rules.

Every rule returns a boolean mask of the rows that FAIL it. The pipeline then acts on
the rule's `action`:
  quarantine  row is removed from the clean table and kept in a quarantine table
  fix         row is repaired automatically by dq.clean (the count shows how many)
  flag        row is kept but tagged in a `dq_flags` column for analysts to filter
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

import pandas as pd

from . import config

Tables = dict[str, pd.DataFrame]


@dataclass(frozen=True)
class Check:
    check_id: str
    table: str
    description: str
    severity: str  # "critical" or "warning"
    action: str    # "quarantine", "fix" or "flag"
    rule: Callable[[Tables], pd.Series]


@dataclass
class CheckResult:
    check_id: str
    table: str
    description: str
    severity: str
    action: str
    rows_checked: int
    rows_failed: int

    @property
    def failure_rate(self) -> float:
        return self.rows_failed / self.rows_checked if self.rows_checked else 0.0

    @property
    def passed(self) -> bool:
        return self.rows_failed == 0


# ---------- reusable rule builders ----------

def duplicate_key(table: str, keys: list[str]) -> Callable[[Tables], pd.Series]:
    def rule(t: Tables) -> pd.Series:
        df = t[table]
        return df[keys].isna().any(axis=1) | df.duplicated(keys, keep="first")
    return rule


def orphan(table: str, column: str, parent: str, parent_column: str | None = None):
    def rule(t: Tables) -> pd.Series:
        return ~t[table][column].isin(t[parent][parent_column or column])
    return rule


def not_in(table: str, column: str, allowed: set):
    return lambda t: ~t[table][column].isin(allowed)


def before(table: str, earlier: str, later: str):
    """Fails when `later` happened before `earlier` (both present)."""
    return lambda t: t[table][later] < t[table][earlier]


BAD_CITY = re.compile(r"[^a-z '\-]")


def malformed_city(table: str, column: str):
    return lambda t: t[table][column].fillna("").str.contains(BAD_CITY)


def short_zip(table: str, column: str):
    return lambda t: t[table][column].str.len() < 5


def _reconciliation_gap(t: Tables) -> pd.Series:
    items = t["order_items"].groupby("order_id")[["price", "freight_value"]].sum().sum(axis=1)
    paid = t["payments"].groupby("order_id")["payment_value"].sum()
    gap = (paid - items).abs()
    return gap[gap > config.RECONCILIATION_TOLERANCE]


def payment_mismatch(t: Tables) -> pd.Series:
    return t["orders"]["order_id"].isin(_reconciliation_gap(t).index)


def outside_brazil(t: Tables) -> pd.Series:
    g, b = t["geolocation"], config.BRAZIL_BBOX
    return ~(g.geolocation_lat.between(b["lat_min"], b["lat_max"])
             & g.geolocation_lng.between(b["lng_min"], b["lng_max"]))


def _translations(t: Tables) -> set:
    return set(t["category_translation"].product_category_name)


# ---------- the rule book ----------

CHECKS: list[Check] = [
    # orders
    Check("ORD-001", "orders", "order_id is present and unique", "critical", "quarantine",
          duplicate_key("orders", ["order_id"])),
    Check("ORD-002", "orders", "customer_id exists in customers", "critical", "quarantine",
          orphan("orders", "customer_id", "customers")),
    Check("ORD-003", "orders", "order_status is a known value", "critical", "quarantine",
          not_in("orders", "order_status", config.ORDER_STATUSES)),
    Check("ORD-004", "orders", "approval is not before purchase", "warning", "flag",
          before("orders", "order_purchase_timestamp", "order_approved_at")),
    Check("ORD-005", "orders", "carrier hand-off is not before purchase", "warning", "flag",
          before("orders", "order_purchase_timestamp", "order_delivered_carrier_date")),
    Check("ORD-006", "orders", "customer delivery is not before carrier hand-off", "warning", "flag",
          before("orders", "order_delivered_carrier_date", "order_delivered_customer_date")),
    Check("ORD-007", "orders", "delivered orders have a delivery date", "warning", "flag",
          lambda t: (t["orders"].order_status == "delivered")
          & t["orders"].order_delivered_customer_date.isna()),
    Check("ORD-008", "orders", "canceled orders have no delivery date", "warning", "flag",
          lambda t: (t["orders"].order_status == "canceled")
          & t["orders"].order_delivered_customer_date.notna()),
    Check("ORD-009", "orders", "order has at least one line item", "warning", "flag",
          lambda t: ~t["orders"].order_id.isin(t["order_items"].order_id)),
    Check("ORD-010", "orders", f"payments match items + freight (±R${config.RECONCILIATION_TOLERANCE:.2f})",
          "warning", "flag", payment_mismatch),
    # order items
    Check("ITM-001", "order_items", "(order_id, order_item_id) is unique", "critical", "quarantine",
          duplicate_key("order_items", ["order_id", "order_item_id"])),
    Check("ITM-002", "order_items", "order_id exists in orders", "critical", "quarantine",
          orphan("order_items", "order_id", "orders")),
    Check("ITM-003", "order_items", "product_id exists in products", "critical", "quarantine",
          orphan("order_items", "product_id", "products")),
    Check("ITM-004", "order_items", "seller_id exists in sellers", "critical", "quarantine",
          orphan("order_items", "seller_id", "sellers")),
    Check("ITM-005", "order_items", "price is greater than zero", "critical", "quarantine",
          lambda t: ~(t["order_items"].price > 0)),
    Check("ITM-006", "order_items", "freight is not negative", "critical", "quarantine",
          lambda t: ~(t["order_items"].freight_value >= 0)),
    # payments
    Check("PAY-001", "payments", "(order_id, payment_sequential) is unique", "critical", "quarantine",
          duplicate_key("payments", ["order_id", "payment_sequential"])),
    Check("PAY-002", "payments", "order_id exists in orders", "critical", "quarantine",
          orphan("payments", "order_id", "orders")),
    Check("PAY-003", "payments", "payment_type is a known method", "warning", "quarantine",
          not_in("payments", "payment_type", config.PAYMENT_TYPES)),
    Check("PAY-004", "payments", "payment_value is greater than zero", "warning", "quarantine",
          lambda t: ~(t["payments"].payment_value > 0)),
    Check("PAY-005", "payments", "installments are at least 1", "warning", "fix",
          lambda t: t["payments"].payment_installments < 1),
    # reviews
    Check("REV-001", "reviews", "(review_id, order_id) is unique", "critical", "quarantine",
          duplicate_key("reviews", ["review_id", "order_id"])),
    Check("REV-002", "reviews", "order_id exists in orders", "critical", "quarantine",
          orphan("reviews", "order_id", "orders")),
    Check("REV-003", "reviews", "review_score is between 1 and 5", "critical", "quarantine",
          lambda t: ~t["reviews"].review_score.between(1, 5)),
    Check("REV-004", "reviews", "review_id is not reused across orders", "warning", "flag",
          lambda t: t["reviews"].review_id.duplicated(keep=False)),
    Check("REV-005", "reviews", "answer is not before review creation", "warning", "flag",
          before("reviews", "review_creation_date", "review_answer_timestamp")),
    # customers
    Check("CUS-001", "customers", "customer_id is present and unique", "critical", "quarantine",
          duplicate_key("customers", ["customer_id"])),
    Check("CUS-002", "customers", "customer_state is a Brazilian state code", "critical", "quarantine",
          not_in("customers", "customer_state", config.BRAZIL_STATES)),
    Check("CUS-003", "customers", "zip prefix keeps its leading zero (5 digits)", "warning", "fix",
          short_zip("customers", "customer_zip_code_prefix")),
    Check("CUS-004", "customers", "zip prefix exists in geolocation", "warning", "flag",
          lambda t: ~t["customers"].customer_zip_code_prefix.str.zfill(5)
          .isin(t["geolocation"].geolocation_zip_code_prefix.str.zfill(5))),
    # products
    Check("PRD-001", "products", "product_id is present and unique", "critical", "quarantine",
          duplicate_key("products", ["product_id"])),
    Check("PRD-002", "products", "product has a category", "warning", "fix",
          lambda t: t["products"].product_category_name.isna()),
    Check("PRD-003", "products", "category has an English translation", "warning", "fix",
          lambda t: t["products"].product_category_name.notna()
          & ~t["products"].product_category_name.isin(_translations(t))),
    Check("PRD-004", "products", "weight is recorded and above zero", "warning", "flag",
          lambda t: ~(t["products"].product_weight_g > 0)),
    # sellers
    Check("SEL-001", "sellers", "seller_id is present and unique", "critical", "quarantine",
          duplicate_key("sellers", ["seller_id"])),
    Check("SEL-002", "sellers", "seller_state is a Brazilian state code", "critical", "quarantine",
          not_in("sellers", "seller_state", config.BRAZIL_STATES)),
    Check("SEL-003", "sellers", "seller_city is a clean city name", "warning", "fix",
          malformed_city("sellers", "seller_city")),
    Check("SEL-004", "sellers", "zip prefix keeps its leading zero (5 digits)", "warning", "fix",
          short_zip("sellers", "seller_zip_code_prefix")),
    # geolocation
    Check("GEO-001", "geolocation", "row is not an exact duplicate", "warning", "fix",
          lambda t: t["geolocation"].duplicated(keep="first")),
    Check("GEO-002", "geolocation", "coordinates fall inside Brazil", "critical", "quarantine",
          outside_brazil),
    Check("GEO-003", "geolocation", "city name is plain ASCII lowercase", "warning", "fix",
          malformed_city("geolocation", "geolocation_city")),
]


def run_checks(tables: Tables, checks: list[Check] = CHECKS):
    """Evaluate every rule on the raw tables. Returns (results, masks by check_id)."""
    results, masks = [], {}
    for check in checks:
        mask = check.rule(tables).fillna(False).astype(bool)
        masks[check.check_id] = mask
        results.append(CheckResult(check.check_id, check.table, check.description, check.severity,
                                   check.action, len(tables[check.table]), int(mask.sum())))
    return results, masks
