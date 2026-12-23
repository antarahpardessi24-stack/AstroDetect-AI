
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"

FEATURE_FILE = DATA_DIR / "signal_specific_features.csv"
CATALOGUE_FILE = DATA_DIR / "astrodetect_pilot_signal_dataset.csv"

OUTPUT_FILE = DATA_DIR / "signal_feature_validation.csv"

features = pd.read_csv(FEATURE_FILE)

catalogue = pd.read_csv(CATALOGUE_FILE)

# Bring in catalogue reference depths
reference = catalogue[
    ["kepoi_name", "koi_depth"]
].drop_duplicates(subset="kepoi_name")

df = features.merge(
    reference,
    on="kepoi_name",
    how="left",
    validate="one_to_one"
)

# Compare estimated depth with catalogue depth
df["depth_difference_ppm"] = (
    df["estimated_depth_ppm"] - df["koi_depth"]
)

df["absolute_depth_difference_ppm"] = (
    df["depth_difference_ppm"].abs()
)

df["depth_ratio"] = (
    df["estimated_depth_ppm"] / df["koi_depth"]
)

# Flag preliminary measurement concerns
df["negative_estimated_depth"] = (
    df["estimated_depth_ppm"] < 0
)

df["low_event_baseline_count"] = (
    df["events_with_local_baseline"] < 5
)

df["low_positive_event_fraction"] = (
    df["positive_depth_event_fraction"] < 0.5
)

df["large_depth_disagreement"] = (
    df["absolute_depth_difference_ppm"]
    > df["koi_depth"].abs() * 0.5
)

df["validation_flags"] = df.apply(
    lambda row: "; ".join([
        flag for flag, condition in [
            ("NEGATIVE_DEPTH", row["negative_estimated_depth"]),
            ("FEW_LOCAL_EVENTS", row["low_event_baseline_count"]),
            ("LOW_POSITIVE_EVENT_FRACTION", row["low_positive_event_fraction"]),
            ("DEPTH_DISAGREEMENT", row["large_depth_disagreement"])
        ]
        if condition
    ]) or "NO_INITIAL_FLAGS",
    axis=1
)

df.to_csv(OUTPUT_FILE, index=False)

print("\n===== SIGNAL FEATURE VALIDATION =====")

print("Signals checked:", len(df))

print(
    "Missing catalogue depths:",
    df["koi_depth"].isna().sum()
)

print(
    "Negative estimated depths:",
    df["negative_estimated_depth"].sum()
)

print(
    "Signals with fewer than 5 locally measurable events:",
    df["low_event_baseline_count"].sum()
)

print(
    "Signals with large depth disagreement:",
    df["large_depth_disagreement"].sum()
)

print("\n===== DEPTH COMPARISON =====")

print(
    df[
        [
            "kepoi_name",
            "koi_depth",
            "estimated_depth_ppm",
            "median_event_depth_ppm",
            "positive_depth_event_fraction",
            "validation_flags"
        ]
    ].to_string(index=False)
)

print("\n===== VALIDATION FLAG COUNTS =====")

print(df["validation_flags"].value_counts())

print("\nSaved to:", OUTPUT_FILE)

print("\nSignal feature validation completed!")
