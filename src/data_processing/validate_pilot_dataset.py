
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"

INPUT_FILE = (
    DATA_DIR / "astrodetect_pilot_signal_dataset.csv"
)

df = pd.read_csv(INPUT_FILE)

print("\n===== ASTRODETECT PILOT DATASET VALIDATION =====")

print("\nDataset shape:", df.shape)

# Check duplicates
print(
    "\nDuplicate signal identifiers:",
    df["kepoi_name"].duplicated().sum()
)

# Check missing values
print(
    "\nColumns with missing values:"
)

missing = df.isnull().sum()

print(
    missing[missing > 0].sort_values(ascending=False)
)

# Check infinite values
numeric_df = df.select_dtypes(include=[np.number])

infinite_counts = np.isinf(numeric_df).sum()

print("\nColumns with infinite values:")

print(
    infinite_counts[infinite_counts > 0]
)

# Check target labels
print("\nTarget distribution:")

print(
    df["target_label"].value_counts()
)

# Check unique stars per class
print("\nUnique stars per class:")

print(
    df.groupby("target_label")["kepid"].nunique()
)

# Check repeated signals per star
print("\nSignals per star:")

print(
    df.groupby("kepid").size().value_counts().sort_index()
)

# Check BLS duration warnings
print("\nDuration boundary counts:")

print(
    df["duration_boundary_either"].value_counts(
        dropna=False
    )
)

# Check period stability
print("\nPeriod stability:")

print(
    df["period_stability"].value_counts(
        dropna=False
    )
)

print("\nValidation completed!")
