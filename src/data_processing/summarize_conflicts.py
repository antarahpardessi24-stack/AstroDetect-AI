
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "processed"
    / "conflicting_koi_labels.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "processed"
    / "conflict_summary.csv"
)

df = pd.read_csv(INPUT_FILE)

df["disposition_group"] = df["koi_disposition"].apply(
    lambda x: " + ".join(eval(x))
)

summary = (
    df["disposition_group"]
    .value_counts()
    .reset_index()
)

summary.columns = ["Disposition Combination", "Star Count"]

summary.to_csv(OUTPUT_FILE, index=False)

print("\n===== CONFLICT SUMMARY =====")
print(summary.to_string(index=False))

print("\nTotal conflicting stars:", len(df))
print("Report saved:", OUTPUT_FILE)
