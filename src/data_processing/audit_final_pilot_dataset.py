
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

INPUT = ROOT / "data/processed/astrodetect_final_pilot_dataset.csv"

df = pd.read_csv(INPUT)

print("\n===== DATASET COLUMN AUDIT =====")
print("Rows:", len(df))
print("Columns:", len(df.columns))

print("\n===== ALL COLUMNS =====")
for i, column in enumerate(df.columns, start=1):
    print(f"{i:02d}. {column}")

identifier_keywords = [
    "kepid", "kepoi_name", "id"
]

label_keywords = [
    "target", "disposition", "reference_label",
    "audit_status", "is_eb", "conflict"
]

catalogue_keywords = [
    "koi_period", "koi_time", "koi_duration",
    "koi_depth", "koi_prad", "koi_steff",
    "koi_score"
]

review_keywords = [
    "review", "status", "flag", "warning"
]

groups = {
    "IDENTIFIERS": identifier_keywords,
    "LABEL_OR_AUDIT_FIELDS": label_keywords,
    "CATALOGUE_FIELDS_REVIEW_REQUIRED": catalogue_keywords,
    "REVIEW_FIELDS": review_keywords
}

print("\n===== POTENTIAL COLUMN GROUPS =====")

for group, keywords in groups.items():
    matched = [
        col for col in df.columns
        if any(word in col.lower() for word in keywords)
    ]
    print(f"\n{group}:")
    for col in matched:
        print(" -", col)

print("\n===== TARGET CHECK =====")
print(df["target_label"].value_counts(dropna=False))

print("\n===== STAR GROUP CHECK =====")
print("Unique stars:", df["kepid"].nunique())
print("Signals per star:")
print(df.groupby("kepid")["kepoi_name"].count().value_counts())

print("\n===== MISSING VALUES =====")
missing = df.isna().sum()
print(missing[missing > 0])

print("\nDataset audit completed.")
