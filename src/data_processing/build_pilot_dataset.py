
import pandas as pd
import numpy as np

from pathlib import Path

# ==========================================
# PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = (
    DATA_DIR / "astrodetect_pilot_signal_dataset.csv"
)

# ==========================================
# LOAD DATASETS
# ==========================================

features = pd.read_csv(
    DATA_DIR / "kepler_features.csv"
)

signals = pd.read_csv(
    DATA_DIR / "signal_level_dataset.csv"
)

bls = pd.read_csv(
    DATA_DIR / "kepler_bls_optimized_comparison.csv"
)

validation = pd.read_csv(
    DATA_DIR / "bls_validation_report.csv"
)

print("\n===== BUILDING ASTRODETECT PILOT DATASET =====")

# ==========================================
# FILTER RELIABLE CATALOGUE LABELS
# ==========================================

reliable_statuses = [
    "CONFIRMED_EXOPLANET_SIGNAL",
    "FALSE_POSITIVE_SIGNAL"
]

pilot_signals = signals[
    signals["audit_status"].isin(reliable_statuses)
].copy()

# ==========================================
# FILTER TO AVAILABLE LIGHT CURVE STARS
# ==========================================

available_stars = set(
    features["kepid"].astype(int)
)

pilot_signals = pilot_signals[
    pilot_signals["kepid"].isin(available_stars)
].copy()

pilot_signals["kepid"] = (
    pilot_signals["kepid"].astype(int)
)

features["kepid"] = features["kepid"].astype(int)
bls["kepid"] = bls["kepid"].astype(int)
validation["kepid"] = validation["kepid"].astype(int)

# ==========================================
# CREATE TARGET LABEL
# ==========================================

pilot_signals["target_label"] = (
    pilot_signals["audit_status"]
    .map({
        "CONFIRMED_EXOPLANET_SIGNAL": 1,
        "FALSE_POSITIVE_SIGNAL": 0
    })
)

# ==========================================
# ATTACH STAR-LEVEL FEATURES
# ==========================================

dataset = pilot_signals.merge(
    features,
    on="kepid",
    how="left",
    validate="many_to_one"
)

# ==========================================
# PIVOT BLS RESULTS
# ==========================================

bls_columns = [
    "kepid",
    "quality_policy",
    "best_period_days",
    "transit_duration_hours",
    "transit_depth_ppm",
    "bls_power",
    "transit_time",
    "duration_at_grid_boundary"
]

bls_selected = bls[bls_columns].copy()

bls_wide = bls_selected.pivot(
    index="kepid",
    columns="quality_policy",
    values=[
        "best_period_days",
        "transit_duration_hours",
        "transit_depth_ppm",
        "bls_power",
        "transit_time",
        "duration_at_grid_boundary"
    ]
)

bls_wide.columns = [
    f"{metric}_{policy}"
    for metric, policy in bls_wide.columns
]

bls_wide = bls_wide.reset_index()

dataset = dataset.merge(
    bls_wide,
    on="kepid",
    how="left",
    validate="many_to_one"
)

# ==========================================
# ATTACH VALIDATION WARNINGS
# ==========================================

validation_columns = [
    "kepid",
    "period_difference_percent",
    "duration_boundary_either",
    "period_stability",
    "duration_warning"
]

dataset = dataset.merge(
    validation[validation_columns],
    on="kepid",
    how="left",
    validate="many_to_one"
)

# ==========================================
# DATA QUALITY CHECKS
# ==========================================

print("\n===== DATASET VALIDATION =====")

print("Total signal records:", len(dataset))

print("Unique stars:", dataset["kepid"].nunique())

print(
    "Duplicate signal identifiers:",
    dataset["kepoi_name"].duplicated().sum()
)

print(
    "Missing star identifiers:",
    dataset["kepid"].isna().sum()
)

print(
    "Missing target labels:",
    dataset["target_label"].isna().sum()
)

print("\nTarget distribution:")

print(
    dataset["target_label"].value_counts().sort_index()
)

print("\nReference label distribution:")

print(
    dataset["reference_label"].value_counts()
)

# ==========================================
# CHECK STAR-LEVEL SPLIT GROUPS
# ==========================================

print("\nUnique stars per target class:")

print(
    dataset.groupby("target_label")["kepid"].nunique()
)

# ==========================================
# SAVE DATASET
# ==========================================

dataset.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\n===== PILOT DATASET CREATED =====")

print("Dataset shape:", dataset.shape)

print("Saved to:", OUTPUT_FILE)

print("\nDataset integration completed!")
