
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

INPUT = ROOT / "data/processed/star_coverage_summary.csv"
OUTPUT = ROOT / "data/processed/pilot_coverage_decisions.csv"

df = pd.read_csv(INPUT)

def classify(row):
    if row["available_quarters"] == 17 and row["very_large_gaps"] == 0:
        return "RETAIN_FOR_PILOT_REVIEW"
    elif row["available_quarters"] >= 14:
        return "REVIEW_INCOMPLETE_COVERAGE"
    else:
        return "HIGH_PRIORITY_REVIEW"

df["coverage_status"] = df.apply(classify, axis=1)

df.to_csv(OUTPUT, index=False)

print("\n===== PILOT COVERAGE DECISIONS =====")
print(
    df[[
        "kepid",
        "available_quarters",
        "largest_gap_days",
        "very_large_gaps",
        "coverage_status"
    ]].to_string(index=False)
)

print("\n===== STATUS COUNTS =====")
print(df["coverage_status"].value_counts())

print("\nSaved:", OUTPUT)
