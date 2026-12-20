"""Download the raw CSVs once, verify them, and read them with explicit types."""
from __future__ import annotations

import hashlib
import json
import time
import urllib.request
from pathlib import Path

import pandas as pd

from . import config

# Keys and zip prefixes stay strings so leading zeros and ids are never mangled.
STRING_COLUMNS = {
    "customer_zip_code_prefix", "seller_zip_code_prefix", "geolocation_zip_code_prefix",
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(refresh: bool = False, retries: int = 3) -> dict:
    """Fetch every source file into data/raw and return a manifest of sizes and hashes."""
    config.RAW_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for table, filename in config.SOURCES.items():
        target = config.RAW_DIR / filename
        if refresh or not target.exists():
            url = config.SOURCE_URL.format(name=filename)
            for attempt in range(1, retries + 1):
                try:
                    tmp = target.with_suffix(".part")
                    urllib.request.urlretrieve(url, tmp)
                    tmp.replace(target)
                    break
                except OSError:
                    if attempt == retries:
                        raise
                    time.sleep(2 ** attempt)
        manifest[table] = {"file": filename, "bytes": target.stat().st_size,
                           "sha256": _sha256(target)}
    (config.RAW_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest


def read_table(table: str) -> pd.DataFrame:
    path = config.RAW_DIR / config.SOURCES[table]
    header = pd.read_csv(path, nrows=0, encoding="utf-8-sig").columns
    dtypes = {c: "string" for c in header if c in STRING_COLUMNS or c.endswith("_id")}
    df = pd.read_csv(path, dtype=dtypes, encoding="utf-8-sig")
    missing = [c for c in config.REQUIRED_COLUMNS[table] if c not in df.columns]
    if missing:
        raise ValueError(f"{table}: schema contract broken, missing columns {missing}")
    for col in config.TIMESTAMP_COLUMNS.get(table, []):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def read_all() -> dict[str, pd.DataFrame]:
    return {table: read_table(table) for table in config.SOURCES}
