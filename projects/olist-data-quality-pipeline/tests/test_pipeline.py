"""Unit tests on small hand-made frames, so they run in a second without the real data."""
import pandas as pd
import pytest

from dq import checks, clean


def tiny_tables():
    ts = pd.Timestamp
    orders = pd.DataFrame({
        "order_id": ["o1", "o2", "o2", "o3"],
        "customer_id": ["c1", "c2", "c2", "zz"],
        "order_status": ["delivered", "delivered", "delivered", "lost"],
        "order_purchase_timestamp": [ts("2018-01-02")] * 4,
        "order_approved_at": [ts("2018-01-02")] * 4,
        "order_delivered_carrier_date": [ts("2018-01-01"), ts("2018-01-03"), ts("2018-01-03"), pd.NaT],
        "order_delivered_customer_date": [ts("2018-01-05"), pd.NaT, pd.NaT, pd.NaT],
        "order_estimated_delivery_date": [ts("2018-01-10")] * 4,
    })
    return {
        "orders": orders,
        "customers": pd.DataFrame({"customer_id": ["c1", "c2"],
                                   "customer_zip_code_prefix": pd.array(["1001", "20000"], dtype="string"),
                                   "customer_city": ["São Paulo / SP", "rio"],
                                   "customer_state": ["SP", "XX"]}),
        "order_items": pd.DataFrame({"order_id": ["o1"], "order_item_id": [1], "product_id": ["p1"],
                                     "seller_id": ["s1"], "price": [10.0], "freight_value": [2.0]}),
        "payments": pd.DataFrame({"order_id": ["o1"], "payment_sequential": [1],
                                  "payment_type": ["credit_card"], "payment_installments": [0],
                                  "payment_value": [12.0]}),
    }


def mask_for(check_id, tables):
    check = next(c for c in checks.CHECKS if c.check_id == check_id)
    return check.rule(tables).fillna(False).astype(bool).tolist()


def test_duplicate_key_flags_second_copy_only():
    assert mask_for("ORD-001", tiny_tables()) == [False, False, True, False]


def test_orphan_customer_detected():
    assert mask_for("ORD-002", tiny_tables()) == [False, False, False, True]


def test_unknown_status_detected():
    assert mask_for("ORD-003", tiny_tables())[3] is True


def test_carrier_before_purchase_detected():
    assert mask_for("ORD-005", tiny_tables()) == [True, False, False, False]


def test_delivered_without_date_detected():
    assert mask_for("ORD-007", tiny_tables()) == [False, True, True, False]


def test_payment_reconciliation_within_tolerance():
    assert mask_for("ORD-010", tiny_tables()) == [False] * 4


def test_short_zip_and_invalid_state():
    t = tiny_tables()
    assert mask_for("CUS-003", t) == [True, False]
    assert mask_for("CUS-002", t) == [False, True]


@pytest.mark.parametrize("raw, expected", [
    ("São Paulo / SP", "sao paulo"),
    ("santa barbara d´oeste", "santa barbara d'oeste"),
    ("sa£o paulo", "sao paulo"),
    ("rio de janeiro, rio de janeiro, brasil", "rio de janeiro"),
    ("vendas@creditparts.com.br", None),
    ("4482255", None),
    (None, None),
])
def test_normalize_city(raw, expected):
    assert clean.normalize_city(raw) == expected


def test_join_ids_combines_reasons():
    idx = pd.RangeIndex(3)
    out = clean._join_ids(idx, {"A": pd.Series([True, False, True]), "B": pd.Series([True, True, False])})
    assert out.tolist() == ["A;B", "B", "A"]
