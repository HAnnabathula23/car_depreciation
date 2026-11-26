"""Depreciation study on data/newcar.csv.

Values are parsed to numbers in memory only (e.g. "$10,300" -> 10300,
"51,000 mi." -> 51000). No data file is rewritten.

Method: the data has no original MSRP, so depreciation is estimated
cross-sectionally. For each brand we fit
    log(price) = a + b*age + c*(miles/10k) + d*accident + e*no_clean_title
and read the coefficients as percentages:
    exp(b)  -> share of value kept per extra year of age (mileage held fixed)
    exp(c)  -> share of value kept per extra 10,000 miles (age held fixed)
    exp(5b + 6c) -> share kept after a typical 5 years / 60,000 miles
95% intervals come from 1,000 bootstrap resamples.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "newcar.csv"
CHARTS = ROOT / "charts"
RESULTS = ROOT / "results"
REF_YEAR = 2024  # newest model year in the data; listings were collected around then
YEARS, MILES_10K = 5, 6  # "typical" ownership: 5 years at ~12k mi/year
RNG = np.random.default_rng(42)
N_BOOT = 1000

# Palette (validated reference palette, light mode)
BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#9a9a9a"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 150, "savefig.bbox": "tight",
    "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2,
    "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlecolor": TEXT,
    "axes.titlelocation": "left", "axes.axisbelow": True,
})
# The source data truncates a few multi-word brands. Labels only; the data is untouched.
DISPLAY = {"Land": "Land Rover", "Alfa": "Alfa Romeo", "Aston": "Aston Martin"}
label = lambda b: DISPLAY.get(b, b)
dollars = FuncFormatter(lambda v, _: f"${v/1000:,.0f}k")


def load():
    d = pd.read_csv(DATA, dtype=str, keep_default_na=False)
    df = pd.DataFrame({
        "brand": d["brand"],
        "model": d["model"],
        "fuel_type": d["fuel_type"],
        "price": d["price"].str.replace(r"[$,]", "", regex=True).astype(float),
        "miles": d["milage"].str.replace(r"[^0-9]", "", regex=True).astype(float),
        "age": REF_YEAR - d["model_year"].astype(int),
        "accident": (d["accident"] == "At least 1 accident or damage reported").astype(float),
        "no_clean_title": (d["clean_title"] != "Yes").astype(float),
    })
    df["log_price"] = np.log(df["price"])
    df["miles_10k"] = df["miles"] / 10_000
    return df


def fit(g):
    X = np.column_stack([np.ones(len(g)), g["age"], g["miles_10k"], g["accident"], g["no_clean_title"]])
    beta, *_ = np.linalg.lstsq(X, g["log_price"].to_numpy(), rcond=None)
    return beta


def summarize(beta):
    _, b_age, b_mi, b_acc, b_title = beta
    return {
        "retention_per_year": np.exp(b_age),
        "retention_per_10k_mi": np.exp(b_mi),
        "retention_5yr_60k": np.exp(YEARS * b_age + MILES_10K * b_mi),
        "accident_effect": np.exp(b_acc) - 1,
    }


def brand_table(df):
    rows = []
    for brand, g in df.groupby("brand"):
        point = summarize(fit(g))
        boots = [summarize(fit(g.iloc[RNG.integers(0, len(g), len(g))])) for _ in range(N_BOOT)]
        b5 = np.array([b["retention_5yr_60k"] for b in boots])
        by = np.array([b["retention_per_year"] for b in boots])
        rows.append({
            "brand": brand, "listings": len(g),
            "median_price": g["price"].median(), "median_age": g["age"].median(),
            "median_miles": g["miles"].median(),
            **point,
            "retention_5yr_lo": np.percentile(b5, 2.5), "retention_5yr_hi": np.percentile(b5, 97.5),
            "retention_year_lo": np.percentile(by, 2.5), "retention_year_hi": np.percentile(by, 97.5),
        })
    return pd.DataFrame(rows).sort_values("retention_5yr_60k", ascending=False).reset_index(drop=True)


def chart_age_curve(df):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    by_age = df[df["age"] <= 20].groupby("age")["price"]
    med, q1, q3 = by_age.median(), by_age.quantile(0.25), by_age.quantile(0.75)
    ax.fill_between(med.index, q1, q3, color=BLUE, alpha=0.15, linewidth=0, label="Middle 50% of listings")
    ax.plot(med.index, med, color=BLUE, lw=2, marker="o", ms=4, label="Median price")
    ax.yaxis.set_major_formatter(dollars)
    ax.set_xlabel("Vehicle age (years)"); ax.set_ylabel("Listing price")
    ax.set_title("Prices fall fastest in the first few years")
    ax.legend(frameon=False)
    fig.savefig(CHARTS / "01_price_by_age.png"); plt.close(fig)


def chart_mileage(df):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    d = df[df["miles"] <= 250_000]
    ax.scatter(d["miles"] / 1000, d["price"], s=8, color=BLUE, alpha=0.25, linewidths=0)
    bins = np.arange(0, 260, 20)
    mid = d.groupby(pd.cut(d["miles"] / 1000, bins), observed=True)["price"].median()
    ax.plot([b.mid for b in mid.index], mid.values, color=ORANGE, lw=2, marker="o", ms=5,
            label="Median per 20k-mile bin")
    ax.set_yscale("log")
    ax.set_yticks([3000, 10000, 30000, 100000, 300000])
    ax.yaxis.set_major_formatter(dollars); ax.yaxis.set_minor_formatter(FuncFormatter(lambda *_: ""))
    ax.set_xlabel("Mileage (thousand miles)"); ax.set_ylabel("Listing price (log scale)")
    ax.set_title("Each extra mile costs value, most steeply early on")
    ax.legend(frameon=False)
    fig.savefig(CHARTS / "02_price_vs_mileage.png"); plt.close(fig)


def chart_brand_ranking(tbl, overall):
    t = tbl.sort_values("retention_5yr_60k")
    fig, ax = plt.subplots(figsize=(8, 9))
    y = np.arange(len(t))
    ax.hlines(y, t["retention_5yr_lo"], t["retention_5yr_hi"], color=GRAY, lw=2)
    ax.scatter(t["retention_5yr_60k"], y, color=BLUE, s=45, zorder=3, edgecolor="white", linewidth=1.5)
    ax.axvline(overall, color=ORANGE, lw=1.5, ls="--")
    ax.text(overall, len(t) - 0.3, f"  all brands {overall:.0%}", color=TEXT2, va="bottom", fontsize=9)
    ax.set_yticks(y, [f"{label(b)}  (n={n})" for b, n in zip(t["brand"], t["listings"])])
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_xlabel("Estimated value kept after 5 years / 60,000 miles (dot = estimate, line = 95% interval)")
    ax.set_title("Which brands hold their value best")
    ax.grid(axis="y", visible=False)
    fig.savefig(CHARTS / "03_brand_retention_ranking.png"); plt.close(fig)


def chart_brand_curves(tbl):
    top, bottom = tbl.head(3), tbl.tail(3)
    ages = np.arange(0, 11)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ends = []
    for color, group in ((BLUE, top), (ORANGE, bottom)):
        for _, r in group.iterrows():
            v = r["retention_per_year"] ** ages * r["retention_per_10k_mi"] ** (1.2 * ages)
            ax.plot(ages, v, color=color, lw=2)
            ends.append([v[-1], f"{label(r['brand'])} {v[-1]:.0%}"])
    # Spread end labels so they never overlap (min gap 4 percentage points).
    ends.sort()
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 0.04)
    for y, text in ends:
        ax.text(10.15, y, text, color=TEXT, va="center", fontsize=9)
    ax.plot([], [], color=BLUE, lw=2, label="Best 3 at holding value")
    ax.plot([], [], color=ORANGE, lw=2, label="Worst 3 at holding value")
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_ylim(0, 1.02); ax.set_xlim(0, 12.5)
    ax.set_xlabel("Years of ownership (at 12,000 miles/year)"); ax.set_ylabel("Share of value kept")
    ax.set_title("Modelled value curves: best vs worst brands")
    ax.legend(frameon=False, loc="lower left")
    fig.savefig(CHARTS / "04_brand_value_curves.png"); plt.close(fig)


def chart_age_vs_miles(tbl):
    fig, ax = plt.subplots(figsize=(8, 6))
    x = 1 - tbl["retention_per_year"]; y = 1 - tbl["retention_per_10k_mi"]
    ax.scatter(x, y, s=np.clip(tbl["listings"], 30, 400) / 2, color=BLUE, alpha=0.7,
               edgecolor="white", linewidth=1.5)
    # Hand-tuned offsets for labels that would otherwise collide.
    nudge = {"Jaguar": (-10, 9), "BMW": (6, -2), "Acura": (-2, 7), "Ford": (-10, -17), "Chevrolet": (6, -6),
             "Lincoln": (-38, 2), "Mercedes-Benz": (6, -8), "Volvo": (-14, -13), "Kia": (6, -6)}
    for xi, yi, b in zip(x, y, tbl["brand"]):
        ax.annotate(label(b), (xi, yi), xytext=nudge.get(b, (4, 3)), textcoords="offset points", fontsize=8, color=TEXT2)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_xlabel("Value lost per extra year of age (mileage held fixed)")
    ax.set_ylabel("Value lost per extra 10,000 miles (age held fixed)")
    ax.set_title("Is it age or mileage that hurts each brand? (dot size = listings)")
    fig.savefig(CHARTS / "05_age_vs_mileage_by_brand.png"); plt.close(fig)


def chart_history(df):
    acc = df.groupby(["accident"])["price"].median()
    overall = summarize(fit(df))
    fig, ax = plt.subplots(figsize=(6, 3))
    labels = ["No accident reported", "At least 1 accident"]
    vals = [acc.get(0.0), acc.get(1.0)]
    ax.barh(labels, vals, color=[BLUE, ORANGE], height=0.5)
    for i, v in enumerate(vals):
        ax.text(v, i, f"  ${v:,.0f}", va="center", color=TEXT, fontsize=9)
    ax.xaxis.set_major_formatter(dollars); ax.grid(axis="y", visible=False)
    ax.set_xlim(0, max(vals) * 1.25)
    ax.set_title(f"Median price by accident history\n(same age & mileage: {overall['accident_effect']:+.0%})",
                 fontsize=10)
    fig.savefig(CHARTS / "06_accident_history.png"); plt.close(fig)


def main():
    CHARTS.mkdir(exist_ok=True); RESULTS.mkdir(exist_ok=True)
    df = load()
    overall = summarize(fit(df))
    tbl = brand_table(df)
    tbl.to_csv(RESULTS / "brand_depreciation.csv", index=False, float_format="%.4f")

    by_age = df.groupby("age")["price"].median()
    pd.DataFrame({"median_price": by_age, "listings": df.groupby("age").size()}).to_csv(
        RESULTS / "median_price_by_age.csv")

    chart_age_curve(df); chart_mileage(df); chart_brand_ranking(tbl, overall["retention_5yr_60k"])
    chart_brand_curves(tbl); chart_age_vs_miles(tbl); chart_history(df)

    print(f"listings analysed: {len(df)}  brands: {df['brand'].nunique()}")
    print("overall:", {k: round(v, 3) for k, v in overall.items()})
    cols = ["brand", "listings", "retention_per_year", "retention_per_10k_mi",
            "retention_5yr_60k", "retention_5yr_lo", "retention_5yr_hi", "median_price", "median_age"]
    print(tbl[cols].round(3).to_string())
    print(by_age.head(12).round(0).to_string())


if __name__ == "__main__":
    main()
