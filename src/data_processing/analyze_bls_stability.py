
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "kepler_bls_optimized_comparison.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "bls_stability_analysis.csv"
)

df = pd.read_csv(INPUT_FILE)

none = df[df["quality_policy"] == "none"].copy()
quality_zero = df[
    df["quality_policy"] == "quality_zero"
].copy()

comparison = none.merge(
    quality_zero,
    on="kepid",
    suffixes=("_none", "_quality_zero")
)

comparison["period_difference_days"] = (
    comparison["best_period_days_none"]
    - comparison["best_period_days_quality_zero"]
).abs()

comparison["period_difference_percent"] = (
    comparison["period_difference_days"]
    / comparison["best_period_days_none"]
) * 100

comparison["duration_boundary_either"] = (
    comparison["duration_at_grid_boundary_none"]
    | comparison["duration_at_grid_boundary_quality_zero"]
)

comparison.to_csv(OUTPUT_FILE, index=False)

print("\n===== BLS QUALITY STABILITY =====")

print(
    comparison[[
        "kepid",
        "best_period_days_none",
        "best_period_days_quality_zero",
        "period_difference_percent",
        "duration_boundary_either"
    ]].round(4).to_string(index=False)
)

print("\n===== SUMMARY =====")

print("Stars compared:", len(comparison))

print(
    "Period differences above 1%:",
    (comparison["period_difference_percent"] > 1).sum()
)

print(
    "Period differences above 10%:",
    (comparison["period_difference_percent"] > 10).sum()
)

print(
    "Stars with duration boundary in either policy:",
    comparison["duration_boundary_either"].sum()
)

print(
    "\nSaved to:",
    OUTPUT_FILE
)
