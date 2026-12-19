"""Reproducible analysis for Ethiopia's sustainable tourism portfolio project."""
from pathlib import Path
import json
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "outputs"
FIG = OUT / "figures"
TAB = OUT / "tables"
for folder in (OUT, FIG, TAB):
    folder.mkdir(parents=True, exist_ok=True)

sns.set_theme(context="notebook", style="whitegrid")


def load_data():
    arrivals = pd.read_csv(DATA / "ethiopia_owid_international_tourist_trips.csv")
    receipts = pd.read_csv(DATA / "ethiopia_tourism_annual.csv")
    context = pd.read_csv(DATA / "ethiopia_tourism_context_indicators.csv")
    heritage = pd.read_csv(DATA / "ethiopia_unesco_heritage_sites.csv")
    reconciliation = pd.read_csv(DATA / "indicator_definition_reconciliation.csv")
    sources = pd.read_csv(DATA / "data_source_register.csv")
    fiscal = pd.read_csv(DATA / "ethiopia_recent_fiscal_year_tourism_announcement.csv")
    return arrivals, receipts, context, heritage, reconciliation, sources, fiscal


def quality_audit(arrivals: pd.DataFrame) -> dict:
    value_col = "Arrivals of tourists from abroad"
    required = {"Entity", "Code", "Year", value_col, "World region according to OWID"}
    missing_columns = sorted(required - set(arrivals.columns))
    if missing_columns:
        raise ValueError(f"Required columns missing from OWID file: {missing_columns}")

    audit = {
        "rows": int(len(arrivals)),
        "columns": int(arrivals.shape[1]),
        "missing_cells": int(arrivals.isna().sum().sum()),
        "duplicate_full_rows": int(arrivals.duplicated().sum()),
        "duplicate_years": int(arrivals["Year"].duplicated().sum()),
        "entities": arrivals["Entity"].dropna().unique().tolist(),
        "country_codes": arrivals["Code"].dropna().unique().tolist(),
        "world_regions": arrivals["World region according to OWID"].dropna().unique().tolist(),
        "year_min": int(arrivals["Year"].min()),
        "year_max": int(arrivals["Year"].max()),
        "unique_years": int(arrivals["Year"].nunique()),
        "negative_arrivals": int((arrivals[value_col] < 0).sum()),
        "zero_arrivals": int((arrivals[value_col] == 0).sum()),
    }
    expected = set(range(audit["year_min"], audit["year_max"] + 1))
    actual = set(arrivals["Year"].dropna().astype(int))
    audit["missing_years"] = sorted(expected - actual)
    audit["arrival_min"] = float(arrivals[value_col].min())
    audit["arrival_max"] = float(arrivals[value_col].max())
    audit["arrival_mean"] = float(arrivals[value_col].mean())
    audit["arrival_median"] = float(arrivals[value_col].median())

    (OUT / "data_quality_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    arrivals.isna().sum().rename("missing_count").to_csv(TAB / "missing_values.csv")
    return audit


def prepare_arrivals(arrivals: pd.DataFrame) -> pd.DataFrame:
    value_col = "Arrivals of tourists from abroad"
    clean = arrivals.copy()
    clean["Year"] = pd.to_numeric(clean["Year"], errors="coerce").astype("Int64")
    clean[value_col] = pd.to_numeric(clean[value_col], errors="coerce")
    clean = clean.dropna(subset=["Year", value_col]).copy()
    clean["Year"] = clean["Year"].astype(int)
    clean = clean.sort_values("Year").reset_index(drop=True)
    if clean["Year"].duplicated().any():
        raise ValueError("More than one OWID observation exists for a year; inspect before analysis.")
    if (clean[value_col] < 0).any():
        raise ValueError("Negative arrivals detected; inspect source data before analysis.")
    clean["arrivals_millions"] = clean[value_col] / 1_000_000
    clean["yoy_change"] = clean[value_col].pct_change() * 100
    clean.to_csv(TAB / "cleaned_owid_arrivals.csv", index=False)
    return clean


def make_outputs(arrivals, receipts, context, heritage):
    value_col = "Arrivals of tourists from abroad"

    # Long-run arrivals trend
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(arrivals["Year"], arrivals[value_col] / 1_000_000, marker="o", linewidth=2)
    ax.set(title="Ethiopia: international tourist arrivals (OWID / UN Tourism)",
           xlabel="Year", ylabel="Arrivals (millions)")
    ax.axvspan(2020, 2021, alpha=0.12, label="COVID-19 period (contextual marker)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG / "international_arrivals_trend.png", dpi=180)
    plt.close(fig)

    # Annual percentage change
    fig, ax = plt.subplots(figsize=(11, 5.5))
    colors = ["#b24a3b" if x < 0 else "#2d7f5e" for x in arrivals["yoy_change"].fillna(0)]
    ax.bar(arrivals["Year"], arrivals["yoy_change"], color=colors)
    ax.axhline(0, linewidth=0.8, color="black")
    ax.set(title="Year-on-year change in international tourist arrivals",
           xlabel="Year", ylabel="Change from previous year (%)")
    fig.tight_layout()
    fig.savefig(FIG / "arrivals_yoy_change.png", dpi=180)
    plt.close(fig)

    # Receipts are kept as a separate source series: do not join to OWID arrivals.
    rec = receipts.copy()
    rec["international_tourism_receipts_usd_billions"] = pd.to_numeric(
        rec["international_tourism_receipts_usd_billions"], errors="coerce")
    rec.to_csv(TAB / "tourism_receipts_separate_series.csv", index=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(rec["year"], rec["international_tourism_receipts_usd_billions"], marker="o")
    ax.set(title="International tourism receipts (UN Tourism factsheet; separate series)",
           xlabel="Calendar year", ylabel="Receipts (USD billions)")
    ax.text(0.01, -0.22,
            "Note: arrivals and receipts are shown separately; arrivals are rounded in the factsheet and are not merged with OWID arrivals.",
            transform=ax.transAxes, fontsize=8, wrap=True)
    fig.tight_layout()
    fig.savefig(FIG / "tourism_receipts_separate.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Heritage inventory summary and static coordinate map
    heritage.to_csv(TAB / "heritage_sites_inventory.csv", index=False)
    type_counts = heritage["heritage_type"].value_counts().rename_axis("heritage_type").reset_index(name="site_count")
    type_counts.to_csv(TAB / "heritage_type_counts.csv", index=False)
    fig, ax = plt.subplots(figsize=(8, 7))
    for kind, group in heritage.groupby("heritage_type"):
        ax.scatter(group["longitude_approx"], group["latitude_approx"], s=65, label=kind, alpha=0.85)
        for _, row in group.iterrows():
            ax.annotate(row["site"], (row["longitude_approx"], row["latitude_approx"]),
                        xytext=(4, 4), textcoords="offset points", fontsize=7)
    ax.set(title="Approximate locations of Ethiopia's UNESCO World Heritage properties",
           xlabel="Longitude", ylabel="Latitude")
    ax.legend(title="Property type")
    fig.tight_layout()
    fig.savefig(FIG / "unesco_heritage_sites_map.png", dpi=180)
    plt.close(fig)

    context.to_csv(TAB / "sustainability_context_indicators.csv", index=False)

    # Compact descriptive statistics and period comparisons
    stats = arrivals[value_col].describe().to_frame("arrivals").reset_index(names="statistic")
    stats.to_csv(TAB / "arrivals_descriptive_statistics.csv", index=False)
    period_rows = []
    for label, start, end in [("1995-2009", 1995, 2009), ("2010-2019", 2010, 2019), ("2020-2024", 2020, 2024)]:
        subset = arrivals[arrivals["Year"].between(start, end)]
        if not subset.empty:
            period_rows.append({"period": label, "start_year": start, "end_year": end,
                                "observations": len(subset), "mean_arrivals": subset[value_col].mean(),
                                "min_arrivals": subset[value_col].min(), "max_arrivals": subset[value_col].max()})
    pd.DataFrame(period_rows).to_csv(TAB / "arrivals_period_summary.csv", index=False)


def main():
    arrivals, receipts, context, heritage, reconciliation, sources, fiscal = load_data()
    audit = quality_audit(arrivals)
    clean = prepare_arrivals(arrivals)
    make_outputs(clean, receipts, context, heritage)
    reconciliation.to_csv(TAB / "indicator_definition_reconciliation.csv", index=False)
    sources.to_csv(TAB / "data_source_register.csv", index=False)
    fiscal.to_csv(TAB / "recent_fiscal_year_announcement_context_only.csv", index=False)
    print("Analysis complete.")
    print(f"OWID arrivals: {audit['year_min']}–{audit['year_max']} | {audit['rows']} rows")
    print(f"Missing cells: {audit['missing_cells']} | Duplicate rows: {audit['duplicate_full_rows']}")
    print(f"Outputs saved in: {OUT}")
    print("Reminder: fiscal-year announcement and approximate investment-chart arrivals are context only, not merged into OWID series.")


if __name__ == "__main__":
    main()
