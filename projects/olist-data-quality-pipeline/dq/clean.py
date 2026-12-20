"""Apply the rule outcomes: quarantine bad rows, tag flagged rows, repair fixable ones."""
from __future__ import annotations

import re
import unicodedata

import pandas as pd

from . import config
from .checks import CHECKS, Tables

_STATE_SUFFIX = re.compile(r"\s*[/,\\(].*$")
_NON_LETTERS = re.compile(r"[^a-z '\-]")
_SPACES = re.compile(r"\s+")


def normalize_city(value) -> str | None:
    """'São Paulo / SP' -> 'sao paulo'; values with digits or e-mails become missing."""
    if pd.isna(value):
        return None
    text = str(value).strip().lower()
    if "@" in text or re.search(r"\d", text):
        return None
    text = text.replace("´", "'").replace("`", "'")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = _STATE_SUFFIX.sub("", text)
    text = _SPACES.sub(" ", _NON_LETTERS.sub("", text)).strip()
    return text or None


def apply(tables: Tables, masks: dict[str, pd.Series]):
    """Return (clean tables, quarantine frame)."""
    by_table: dict[str, list] = {}
    for check in CHECKS:
        by_table.setdefault(check.table, []).append(check)

    clean, quarantined = {}, []
    for table, checks in by_table.items():
        df = tables[table].copy()
        q_ids = [c.check_id for c in checks if c.action == "quarantine"]
        f_ids = [c.check_id for c in checks if c.action == "flag"]

        reasons = _join_ids(df.index, {i: masks[i] for i in q_ids})
        bad = reasons != ""
        if bad.any():
            q = df[bad].copy()
            quarantined.append(pd.DataFrame({
                "table_name": table,
                "failed_checks": reasons[bad].values,
                "record_json": q.astype(str).to_json(orient="records", lines=True).splitlines(),
            }))
        df = df[~bad].copy()
        if f_ids:
            df["dq_flags"] = _join_ids(df.index, {i: masks[i].loc[df.index] for i in f_ids})
        clean[table] = df

    clean = _fix(clean, tables, masks)
    quarantine = (pd.concat(quarantined, ignore_index=True) if quarantined
                  else pd.DataFrame(columns=["table_name", "failed_checks", "record_json"]))
    return clean, quarantine


def _join_ids(index, masks: dict[str, pd.Series]) -> pd.Series:
    out = pd.Series("", index=index, dtype="object")
    for check_id, mask in masks.items():
        hit = mask.reindex(index, fill_value=False)
        out[hit] = out[hit].where(out[hit] == "", out[hit] + ";") + check_id
    return out


def _fix(clean: Tables, raw: Tables, masks) -> Tables:
    # PAY-005: a payment always has at least one installment.
    pay = clean["payments"]
    pay.loc[pay.payment_installments < 1, "payment_installments"] = 1

    # PRD-002/003/004: fix the misspelt source columns, fill and translate categories.
    prd = clean["products"].rename(columns=lambda c: c.replace("lenght", "length"))
    prd["product_category_name"] = prd.product_category_name.fillna("uncategorized")
    translation = dict(zip(raw["category_translation"].product_category_name,
                           raw["category_translation"].product_category_name_english))
    translation.update(config.EXTRA_CATEGORY_TRANSLATIONS)
    translation["uncategorized"] = "uncategorized"
    prd["product_category_name_english"] = prd.product_category_name.map(translation)
    prd.loc[~(prd.product_weight_g > 0), "product_weight_g"] = pd.NA
    clean["products"] = prd

    # SEL-003 and customer cities: one consistent spelling for joins and maps.
    clean["sellers"]["seller_city"] = clean["sellers"].seller_city.map(normalize_city)
    clean["customers"]["customer_city"] = clean["customers"].customer_city.map(normalize_city)

    # CUS-003 / SEL-004: zip prefixes lost their leading zero in two of the source files.
    for table, col in (("customers", "customer_zip_code_prefix"), ("sellers", "seller_zip_code_prefix")):
        clean[table][col] = clean[table][col].str.zfill(5)

    # GEO-001/003: drop exact duplicates, normalise names, then one centroid per zip prefix.
    geo = clean["geolocation"]
    geo = geo[~masks["GEO-001"].loc[geo.index]].copy()
    geo["geolocation_city"] = geo.geolocation_city.map(normalize_city)
    clean["geolocation"] = (
        geo.groupby("geolocation_zip_code_prefix")
        .agg(lat=("geolocation_lat", "median"), lng=("geolocation_lng", "median"),
             city=("geolocation_city", lambda s: s.mode().iat[0] if s.notna().any() else None),
             state=("geolocation_state", lambda s: s.mode().iat[0]),
             source_points=("geolocation_lat", "size"))
        .reset_index()
        .rename(columns={"geolocation_zip_code_prefix": "zip_code_prefix"})
    )
    return clean
