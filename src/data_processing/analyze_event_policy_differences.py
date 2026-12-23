
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"

INPUT_FILE = DATA_DIR / "event_quality_policy_comparison.csv"

OUTPUT_FILE = DATA_DIR / "event_policy_difference_report.csv"

df = pd.read_csv(INPUT_FILE)

# Separate the two quality policies
all_valid = df[
    df["quality_policy"] == "all_valid"
].copy()

quality_zero = df[
    df["quality_policy"] == "quality_zero"
].copy()

keys = ["kepoi_name", "kepid", "event_number"]

# Match the same predicted events
merged = all_valid.merge(
    quality_zero,
    on=keys,
    suffixes=("_all", "_zero"),
    validate="one_to_one"
)

# Compare events usable under both policies
matched_usable = (
    merged["event_usable_all"].astype(bool)
    & merged["event_usable_zero"].astype(bool)
)

merged["both_policies_usable"] = matched_usable

merged["depth_difference_ppm"] = (
    merged["event_depth_ppm_zero"]
    - merged["event_depth_ppm_all"]
)

merged["absolute_depth_difference_ppm"] = (
    merged["depth_difference_ppm"].abs()
)

results = []

for signal_id, group in merged.groupby("kepoi_name"):

    both = group[group["both_policies_usable"]]

    differences = (
        both["depth_difference_ppm"]
        .dropna()
        .to_numpy()
    )

    results.append({
        "kepoi_name": signal_id,
        "kepid": int(group["kepid"].iloc[0]),
        "total_predicted_events": len(group),
        "usable_all_valid": int(group["event_usable_all"].sum()),
        "usable_quality_zero": int(group["event_usable_zero"].sum()),
        "usable_under_both": len(both),
        "median_depth_difference_ppm": (
            np.median(differences)
            if len(differences) else np.nan
        ),
        "median_absolute_difference_ppm": (
            np.median(np.abs(differences))
            if len(differences) else np.nan
        )
    })

summary = pd.DataFrame(results)

merged.to_csv(OUTPUT_FILE, index=False)

SUMMARY_FILE = DATA_DIR / "event_policy_signal_comparison.csv"

summary.to_csv(SUMMARY_FILE, index=False)

print("\n===== MATCHED EVENT POLICY ANALYSIS =====")

print("Matched predicted events:", len(merged))

print("Usable under both policies:", matched_usable.sum())

print(
    "Events usable only under all_valid:",
    (
        merged["event_usable_all"].astype(bool)
        & ~merged["event_usable_zero"].astype(bool)
    ).sum()
)

print("\n===== SIGNAL-WISE DIFFERENCES =====")

print(summary.round(3).to_string(index=False))

print("\nDetailed comparison saved to:", OUTPUT_FILE)
print("Signal summary saved to:", SUMMARY_FILE)

print("\nPolicy difference analysis completed!")
