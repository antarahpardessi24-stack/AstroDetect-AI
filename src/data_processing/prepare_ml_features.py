
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.impute import SimpleImputer

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"

INPUT_FILE = (
    DATA_DIR / "astrodetect_pilot_signal_dataset.csv"
)

OUTPUT_FILE = (
    DATA_DIR / "astrodetect_ml_baseline.csv"
)

df = pd.read_csv(INPUT_FILE)

print("\n===== PREPARING BASELINE ML DATASET =====")

# Keep identifiers and target separately
identifiers = df[
    ["kepoi_name", "kepid", "target_label"]
].copy()

# Initial statistical feature set
feature_columns = [
    "observations",
    "time_span_days",
    "mean_flux",
    "median_flux",
    "std_flux",
    "min_flux",
    "max_flux",
    "flux_range",
    "median_absolute_deviation",
    "variability_ppm",
    "skewness",
    "kurtosis"
]

X = df[feature_columns].copy()

# Replace infinite values
X = X.replace(
    [np.inf, -np.inf],
    np.nan
)

# Median imputation
imputer = SimpleImputer(
    strategy="median"
)

X_imputed = pd.DataFrame(
    imputer.fit_transform(X),
    columns=feature_columns
)

# Combine identifiers, features and target
baseline = pd.concat(
    [
        identifiers.reset_index(drop=True),
        X_imputed.reset_index(drop=True)
    ],
    axis=1
)

baseline.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\n===== BASELINE DATASET SUMMARY =====")

print("Dataset shape:", baseline.shape)

print(
    "Unique stars:",
    baseline["kepid"].nunique()
)

print(
    "Missing feature values:",
    baseline[feature_columns].isna().sum().sum()
)

print("\nTarget distribution:")

print(
    baseline["target_label"].value_counts()
)

print("\nFeatures used:")

print(feature_columns)

print("\nSaved to:", OUTPUT_FILE)

print("\nBaseline dataset preparation completed!")
