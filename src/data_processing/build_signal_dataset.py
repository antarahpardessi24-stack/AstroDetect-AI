
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_PATH = BASE_DIR / "data/processed/koi_label_audit.csv"
OUTPUT_PATH = BASE_DIR / "data/processed/signal_level_dataset.csv"

# Load the audited catalogue
df = pd.read_csv(INPUT_PATH)

# Select the columns needed for signal-level analysis
columns = [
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
    "audit_status"
]

signals = df[columns].copy()

# Standardise signal and host-star identifiers
signals["kepoi_name"] = signals["kepoi_name"].astype(str).str.strip()
signals["kepid"] = pd.to_numeric(
    signals["kepid"], errors="coerce"
).astype("Int64")

# Preserve catalogue disposition as the reference label
signals["reference_label"] = (
    signals["koi_disposition"].str.upper().str.strip()
)

# Convert numeric signal properties to numeric types
numeric_columns = [
    "koi_score",
    "koi_period",
    "koi_time0bk",
    "koi_duration",
    "koi_depth",
    "koi_prad",
    "koi_steff"
]

for column in numeric_columns:
    signals[column] = pd.to_numeric(
        signals[column], errors="coerce"
    )

# Save without removing records or filling missing values
signals.to_csv(OUTPUT_PATH, index=False)

print("\n===== SIGNAL-LEVEL DATASET =====")
print("Total signal records:", len(signals))
print("Unique signal identifiers:", signals["kepoi_name"].nunique())
print("Unique host stars:", signals["kepid"].nunique())

print("\nReference label distribution:")
print(signals["reference_label"].value_counts().to_string())

print("\nMissing numerical values:")
print(signals[numeric_columns].isnull().sum().to_string())

print("\nDuplicate signal identifiers:",
      signals["kepoi_name"].duplicated().sum())

print("\nSaved:", OUTPUT_PATH)
