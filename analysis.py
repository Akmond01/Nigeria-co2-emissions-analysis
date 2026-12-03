"""Nigeria CO2 emissions by sector (World Bank WDI / EDGAR data).

Reads the World Bank WDI download in data/raw/, reshapes it to long format,
checks it, calculates sector shares and annual totals, fits a linear trend,
and writes tables and charts to outputs/.

Usage:
    python analysis.py [path/to/wdi_download.csv]
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DEFAULT_INPUT = Path("data/raw/world_bank_wdi_nigeria_co2_by_sector.csv")
PROCESSED_PATH = Path("data/processed/nigeria_co2_by_sector_long.csv")
OUTPUT_DIR = Path("outputs")
N_SERIES_ROWS = 8  # the data block is 8 sector series; the rest of the file is metadata
MIN_PIE_SHARE = 3.0  # sectors below this share (%) are grouped as "Other" in the pie


def load_wdi(path: Path) -> pd.DataFrame:
    """Read the data block of a WDI wide-format download and return long format."""
    # The file is Windows-1252 and the metadata below the data block is not valid CSV
    # for a plain read, so only the data rows are read.
    wide = pd.read_csv(path, encoding="cp1252", nrows=N_SERIES_ROWS, na_values=[".."])

    year_cols = {c: int(c[:4]) for c in wide.columns if "[YR" in c}
    wide = wide.rename(columns=year_cols)

    wide["sector"] = (
        wide["Series Name"]
        .str.replace(r"^Carbon dioxide \(CO2\) emissions from ", "", regex=True)
        .str.replace(r" \(Mt CO2e\)$", "", regex=True)
        .str.strip()
    )

    long = wide.melt(
        id_vars=["sector"],
        value_vars=sorted(year_cols.values()),
        var_name="year",
        value_name="emissions_mtco2e",
    )
    long["year"] = long["year"].astype(int)
    return long


def check(long: pd.DataFrame) -> pd.DataFrame:
    """Report data gaps and return only the rows that have values."""
    no_data_sectors = sorted(
        long.groupby("sector")["emissions_mtco2e"].apply(lambda s: s.isna().all()).loc[lambda s: s].index
    )
    no_data_years = sorted(
        long.groupby("year")["emissions_mtco2e"].apply(lambda s: s.isna().all()).loc[lambda s: s].index
    )
    if no_data_sectors:
        print(f"Sectors with no data (excluded): {no_data_sectors}")
    if no_data_years:
        print(f"Years with no data (excluded): {no_data_years}")

    data = long.dropna(subset=["emissions_mtco2e"]).copy()

    partial = data.groupby("year")["sector"].nunique()
    if partial.nunique() > 1:
        raise ValueError(f"Sector count differs between years:\n{partial}")
    if data.duplicated(["year", "sector"]).any():
        raise ValueError("Duplicate year/sector rows found")
    if (data["emissions_mtco2e"] < 0).any():
        print("Warning: negative values found; shares are calculated on the net total.")
    return data


def sector_shares(df: pd.DataFrame) -> pd.DataFrame:
    totals = (
        df.groupby("sector", as_index=False)["emissions_mtco2e"]
        .sum()
        .rename(columns={"emissions_mtco2e": "cumulative_mtco2e"})
    )
    totals["share_pct"] = 100 * totals["cumulative_mtco2e"] / totals["cumulative_mtco2e"].sum()
    return totals.sort_values("share_pct", ascending=False).reset_index(drop=True)


def annual_totals(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("year", as_index=False)["emissions_mtco2e"]
        .sum()
        .rename(columns={"emissions_mtco2e": "total_mtco2e"})
    )


def linear_trend(annual: pd.DataFrame) -> tuple[float, float]:
    """Return slope (Mt CO2e per year) and slope as % of the mean annual total."""
    slope, _ = np.polyfit(annual["year"], annual["total_mtco2e"], 1)
    return slope, 100 * slope / annual["total_mtco2e"].mean()


def plot_trend(annual: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(annual["year"], annual["total_mtco2e"], marker="o")
    ax.set_title(f"Nigeria total CO2 emissions, {annual['year'].min()}-{annual['year'].max()}")
    ax.set_xlabel("Year")
    ax.set_ylabel("Mt CO2e")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_sector_lines(df: pd.DataFrame, shares: pd.DataFrame, path: Path) -> None:
    wide = df.pivot(index="year", columns="sector", values="emissions_mtco2e")
    fig, ax = plt.subplots(figsize=(9, 5))
    for sector in shares["sector"]:
        ax.plot(wide.index, wide[sector], marker="o", markersize=3, label=sector)
    ax.set_title("Emissions by sector")
    ax.set_xlabel("Year")
    ax.set_ylabel("Mt CO2e")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="center left", bbox_to_anchor=(1.01, 0.5))
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_bar(shares: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    ordered = shares.sort_values("share_pct")
    ax.barh(ordered["sector"], ordered["share_pct"])
    ax.set_title("Share of cumulative emissions by sector")
    ax.set_xlabel("% of cumulative emissions")
    for y, v in enumerate(ordered["share_pct"]):
        ax.text(v, y, f" {v:.2f}%", va="center", fontsize=8)
    ax.set_xlim(0, ordered["share_pct"].max() * 1.15)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_pie(shares: pd.DataFrame, path: Path) -> None:
    main = shares[shares["share_pct"] >= MIN_PIE_SHARE]
    other = shares.loc[shares["share_pct"] < MIN_PIE_SHARE, "share_pct"].sum()
    labels = list(main["sector"])
    values = list(main["share_pct"])
    if other > 0:
        labels.append("Other (<3% each)")
        values.append(other)
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90, counterclock=False)
    ax.set_title("Share of cumulative emissions by sector")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main() -> None:
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    OUTPUT_DIR.mkdir(exist_ok=True)
    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)

    df = check(load_wdi(input_path))
    shares = sector_shares(df)
    annual = annual_totals(df)
    slope, slope_pct = linear_trend(annual)

    df.sort_values(["year", "sector"]).to_csv(PROCESSED_PATH, index=False)
    shares.round(2).to_csv(OUTPUT_DIR / "sector_shares.csv", index=False)
    annual.round(2).to_csv(OUTPUT_DIR / "annual_totals.csv", index=False)
    plot_trend(annual, OUTPUT_DIR / "emissions_trend.png")
    plot_sector_lines(df, shares, OUTPUT_DIR / "sector_trends.png")
    plot_bar(shares, OUTPUT_DIR / "sector_share_bar.png")
    plot_pie(shares, OUTPUT_DIR / "sector_share_pie.png")

    first, last = annual.iloc[0], annual.iloc[-1]
    change_pct = 100 * (last["total_mtco2e"] / first["total_mtco2e"] - 1)

    print(f"\nYears: {df['year'].min()}-{df['year'].max()}, sectors with data: {df['sector'].nunique()}")
    print("\nCumulative share by sector:")
    print(shares.round(2).to_string(index=False))
    print(
        f"\nTotal: {first['total_mtco2e']:.1f} Mt in {int(first['year'])} -> "
        f"{last['total_mtco2e']:.1f} Mt in {int(last['year'])} ({change_pct:+.1f}%)"
    )
    print(f"Linear trend: {slope:+.2f} Mt CO2e per year ({slope_pct:+.2f}% of the mean annual total)")
    print(f"Outputs written to {OUTPUT_DIR}/ and {PROCESSED_PATH}")


if __name__ == "__main__":
    main()
