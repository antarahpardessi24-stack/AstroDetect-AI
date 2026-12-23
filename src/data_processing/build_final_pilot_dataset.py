
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"

FILES = {
    "signals": DATA_DIR / "astrodetect_pilot_signal_dataset.csv",
    "features": DATA_DIR / "kepler_features.csv",
    "event_summary": DATA_DIR / "all_signal_event_quality_report.csv",
    "policy_summary": DATA_DIR / "event_quality_policy_summary.csv",
    "policy_difference": DATA_DIR / "event_policy_signal_comparison.csv",
    "coverage": DATA_DIR / "transit_coverage_summary.csv",
    "signal_features": DATA_DIR / "signal_specific_features.csv"
}

OUTPUT_FILE = DATA_DIR / "astrodetect_final_pilot_dataset.csv"

for name, path in FILES.items():
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {name} file: {path}"
        )

signals = pd.read_csv(FILES["signals"])

features = pd.read_csv(FILES["features"])

event_summary = pd.read_csv(FILES["event_summary"])

policy = pd.read_csv(FILES["policy_summary"])

policy_difference = pd.read_csv(
    FILES["policy_difference"]
)

coverage = pd.read_csv(FILES["coverage"])

signal_features = pd.read_csv(
    FILES["signal_features"]
)

# Keep only reliable signal-level catalogue records
df = signals.copy()

# Merge star-level features
df = df.merge(
    features,
    on="kepid",
    how="left",
    validate="many_to_one"
)

# Merge all-signal event quality report
df = df.merge(
    event_summary,
    on=["kepoi_name", "kepid"],
    how="left",
    validate="one_to_one"
)

# Keep the quality-zero summary as a separate measurement
quality_zero = policy[
    policy["quality_policy"] == "quality_zero"
].drop(columns=["quality_policy"])

quality_zero = quality_zero.rename(
    columns={
        "usable_events": "quality_zero_usable_events",
        "usable_event_fraction": "quality_zero_event_fraction",
        "median_depth_ppm": "quality_zero_median_depth_ppm",
        "mad_depth_ppm": "quality_zero_mad_depth_ppm",
        "positive_event_fraction": "quality_zero_positive_fraction"
    }
)

df = df.merge(
    quality_zero,
    on="kepoi_name",
    how="left",
    validate="one_to_one"
)

# Merge matched-policy differences
df = df.merge(
    policy_difference,
    on=["kepoi_name", "kepid"],
    how="left",
    validate="one_to_one"
)

# Merge transit coverage
df = df.merge(
    coverage,
    on=["kepoi_name", "kepid"],
    how="left",
    validate="one_to_one"
)

# Merge signal-specific measurements
signal_columns = [
    "kepoi_name",
    "estimated_depth_ppm",
    "median_event_depth_ppm",
    "event_depth_std_ppm",
    "positive_depth_event_fraction",
    "observed_events",
    "events_with_local_baseline"
]

df = df.merge(
    signal_features[signal_columns],
    on="kepoi_name",
    how="left",
    validate="one_to_one"
)

# Basic integrity checks
print("\n===== FINAL PILOT DATASET =====")

print("Dataset shape:", df.shape)

print("Unique signals:", df["kepoi_name"].nunique())

print("Unique stars:", df["kepid"].nunique())

print(
    "Duplicate signal identifiers:",
    df["kepoi_name"].duplicated().sum()
)

print("\nTarget distribution:")
print(df["target_label"].value_counts())

print("\nMissing values:")
missing = df.isna().sum()
print(missing[missing > 0])

print("\nQuality review status:")
print(df["review_status"].value_counts(dropna=False))

# Preserve all rows, including uncertain measurements.
df.to_csv(OUTPUT_FILE, index=False)

print("\nSaved to:", OUTPUT_FILE)

print("\nFinal pilot dataset creation completed!")
