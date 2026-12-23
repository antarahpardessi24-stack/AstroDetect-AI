
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed"

INPUT = DATA / "astrodetect_final_pilot_dataset.csv"
OUTPUT = DATA / "astrodetect_modeling_pilot.csv"

df = pd.read_csv(INPUT)

# Remove duplicate star-level feature copies
duplicate_columns = [
    col for col in df.columns
    if col.endswith("_y")
]

df = df.drop(columns=duplicate_columns)

# Explicitly exclude identifiers, labels and catalogue-derived fields
excluded_columns = [
    "kepoi_name",
    "kepid",
    "koi_disposition",
    "koi_pdisposition",
    "koi_score",
    "koi_period",
    "koi_time0bk",
    "koi_duration",
    "koi_depth",
    "koi_prad",
    "koi_steff",
    "is_eb",
    "has_conflicting_dispositions",
    "audit_status",
    "reference_label",
    "target_label",
    "review_status",
    "duration_warning",
    "period_stability"
]

# Remove columns that are not appropriate predictors
df = df.drop(
    columns=[
        col for col in excluded_columns
        if col in df.columns and col != "target_label"
    ]
)

# Keep target and grouping identifier separately
original = pd.read_csv(INPUT)

df["kepid"] = original["kepid"]
df["kepoi_name"] = original["kepoi_name"]
df["target_label"] = original["target_label"]

# Save
df.to_csv(OUTPUT, index=False)

print("\n===== MODELING PILOT DATASET =====")
print("Shape:", df.shape)
print("Unique signals:", df["kepoi_name"].nunique())
print("Unique stars:", df["kepid"].nunique())

print("\nTarget distribution:")
print(df["target_label"].value_counts())

print("\nMissing values:")
missing = df.isna().sum()
print(missing[missing > 0])

print("\nSaved to:", OUTPUT)
print("\nModeling pilot dataset created!")
