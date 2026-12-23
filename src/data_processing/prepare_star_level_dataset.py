
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"

INPUT_FILE = DATA_DIR / "astrodetect_ml_baseline.csv"
OUTPUT_FILE = DATA_DIR / "astrodetect_star_level_dataset.csv"

df = pd.read_csv(INPUT_FILE)

print("\n===== STAR-LEVEL DATASET PREPARATION =====")

# Check whether each star has only one target label
label_counts = df.groupby("kepid")["target_label"].nunique()

conflicting_stars = label_counts[label_counts > 1]

if not conflicting_stars.empty:
    print("\nConflicting labels found for these stars:")
    print(conflicting_stars)
    raise ValueError(
        "Resolve conflicting labels before creating the star-level dataset."
    )

# Features used for modelling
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

# Check whether features are consistent across signals from each star
for column in feature_columns:
    inconsistent = (
        df.groupby("kepid")[column].nunique(dropna=False) > 1
    )

    if inconsistent.any():
        print(f"\nInconsistent feature values found: {column}")
        raise ValueError(
            f"Feature {column} differs between signals from the same star."
        )

# Keep one record per star
star_level = (
    df.groupby("kepid", as_index=False)
    .agg(
        target_label=("target_label", "first"),
        signal_count=("kepoi_name", "count"),
        **{
            column: (column, "first")
            for column in feature_columns
        }
    )
)

star_level.to_csv(OUTPUT_FILE, index=False)

print("\n===== STAR-LEVEL DATASET SUMMARY =====")

print("Dataset shape:", star_level.shape)

print("Unique stars:", star_level["kepid"].nunique())

print("\nTarget distribution:")
print(star_level["target_label"].value_counts())

print("\nSignals per star:")
print(star_level["signal_count"].value_counts().sort_index())

print("\nMissing values:")
print(star_level.isna().sum().sum())

print("\nSaved to:", OUTPUT_FILE)

print("\nStar-level dataset preparation completed!")
