"""Build data/newcar.csv: a filtered copy of data/used_cars.csv.

Only rows and columns are dropped. Every value that remains is written exactly
as it appears in the original file (all columns are read as text, nothing is
parsed, rounded or renamed). The original used_cars.csv is never modified.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "used_cars.csv"
OUT = ROOT / "data" / "newcar.csv"

# Columns not needed for a depreciation study (cosmetic / free-text specs).
DROP_COLS = ["engine", "transmission", "ext_col", "int_col"]
MIN_YEAR = 2000          # older cars behave like classics/collectibles, not depreciating assets
MAX_PRICE = 500_000      # exclude hypercar outliers (a handful of $0.7M-$3M listings)
MIN_BRAND_LISTINGS = 30  # brands with fewer listings can't support a per-brand estimate


def main():
    raw = pd.read_csv(SRC, dtype=str, keep_default_na=False)
    # Parsed copies used only to decide which rows to keep.
    price = raw["price"].str.replace(r"[$,]", "", regex=True).astype(int)
    year = raw["model_year"].astype(int)

    keep = (year >= MIN_YEAR) & (price <= MAX_PRICE)
    counts = raw.loc[keep, "brand"].value_counts()
    keep &= raw["brand"].isin(counts[counts >= MIN_BRAND_LISTINGS].index)

    out = raw.loc[keep].drop(columns=DROP_COLS)
    out.to_csv(OUT, index=False)

    # Self-check: every kept cell is byte-identical to the original.
    check = pd.read_csv(OUT, dtype=str, keep_default_na=False)
    orig = raw.loc[keep, out.columns].reset_index(drop=True)
    assert check.equals(orig), "newcar.csv values differ from the original!"

    print(f"original: {len(raw)} rows x {raw.shape[1]} cols")
    print(f"  dropped model_year < {MIN_YEAR}: {(year < MIN_YEAR).sum()}")
    print(f"  dropped price > ${MAX_PRICE:,}: {(price > MAX_PRICE).sum()}")
    print(f"newcar.csv: {len(out)} rows x {out.shape[1]} cols, {out['brand'].nunique()} brands")


if __name__ == "__main__":
    main()
