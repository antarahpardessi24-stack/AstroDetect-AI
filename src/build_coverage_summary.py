
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

GAP_FILE = ROOT / "data/processed/cadence_gap_classification.csv"
QUARTER_FILE = ROOT / "data/processed/quarter_gap_comparison.csv"
OUTPUT_FILE = ROOT / "data/processed/star_coverage_summary.csv"


def main():
    gaps = pd.read_csv(GAP_FILE)
    quarters = pd.read_csv(QUARTER_FILE)

    gaps["kepid"] = gaps["kepid"].astype(str)
    quarters["kepid"] = quarters["kepid"].astype(str)

    # Cadence gap summary
    gap_summary = (
        gaps.groupby("kepid")
        .agg(
            total_gaps=("gap_days", "count"),
            short_gaps=("gap_type", lambda x: (x == "SHORT_GAP").sum()),
            large_gaps=("gap_type", lambda x: (x == "LARGE_GAP").sum()),
            very_large_gaps=("gap_type", lambda x: (x == "VERY_LARGE_GAP").sum()),
            largest_gap_days=("gap_days", "max"),
            estimated_missing_cadences=("estimated_missing_cadences", "sum")
        )
        .reset_index()
    )

    # Quarter product summary
    quarter_summary = (
        quarters.groupby("kepid")
        .agg(
            available_quarters=("quarter", "nunique"),
            checked_quarters=("quarter", "count"),
            successful_products=(
                "status",
                lambda x: (x.astype(str).str.strip().str.upper() == "SUCCESS").sum()
            )
        )
        .reset_index()
    )

    # Merge summaries
    summary = pd.merge(
        gap_summary,
        quarter_summary,
        on="kepid",
        how="outer"
    )

    summary = summary.sort_values("kepid")

    summary.to_csv(OUTPUT_FILE, index=False)

    print("\n===== STAR COVERAGE SUMMARY =====")
    print(summary.to_string(index=False))

    print("\n===== VALIDATION =====")
    print("Total stars:", len(summary))
    print("Total successful quarter downloads:",
          int(summary["successful_products"].sum()))
    print("Stars with incomplete quarter coverage:",
          int((summary["available_quarters"] < 17).sum()))

    print("\nSaved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
