
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "external"
    / "kepler_koi_catalogue.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

# Keep confirmed and false-positive records
df = df[
    df["koi_disposition"].isin(
        ["CONFIRMED", "FALSE POSITIVE"]
    )
].copy()

# Create numerical class labels
df["label"] = df["koi_disposition"].map({
    "CONFIRMED": 1,
    "FALSE POSITIVE": 0
})

# Keep relevant columns
columns = [
    "kepid",
    "kepoi_name",
    "koi_disposition",
    "koi_period",
    "koi_duration",
    "koi_depth",
    "koi_prad",
    "koi_steff",
    "label"
]

df = df[columns]

# Save prepared catalogue
output_file = OUTPUT_DIR / "koi_labelled_dataset.csv"
df.to_csv(output_file, index=False)

print("\n===== KOI LABELLED DATASET =====")
print("Total records:", len(df))
print("Unique stars:", df["kepid"].nunique())

print("\nClass distribution:")
print(df["label"].value_counts())

print("\nMissing values:")
print(df.isnull().sum())

print("\nSaved to:", output_file)
