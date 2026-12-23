
import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"
OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "processed" / "quality_analysis_summary.csv"
)

csv_files = sorted(INPUT_DIR.glob("KIC_*_long_cadence.csv"))

results = []

print("\n===== QUALITY ANALYSIS: ALL KEPLER STARS =====")

for file_path in csv_files:

    kepid = int(file_path.stem.split("_")[1])
    df = pd.read_csv(file_path)

    time_values = pd.to_numeric(df["time"], errors="coerce")
    flux_values = pd.to_numeric(df["flux"], errors="coerce")
    quality = pd.to_numeric(df["quality"], errors="coerce")

    valid_time = np.isfinite(time_values)
    valid_flux = np.isfinite(flux_values)
    valid_both = valid_time & valid_flux

    good_quality = quality.eq(0)
    nonzero_quality = quality.notna() & quality.ne(0)

    # Check duplicate timestamps
    duplicate_times = time_values[valid_time].duplicated().sum()

    # Calculate time gaps using sorted, unique timestamps
    valid_times = np.sort(time_values[valid_time].unique())
    time_diffs = np.diff(valid_times)

    positive_diffs = time_diffs[time_diffs > 0]

    if len(positive_diffs) > 0:
        median_cadence = np.median(positive_diffs)
        large_gaps = np.sum(positive_diffs > 1.5 * median_cadence)
        largest_gap = np.max(positive_diffs)
    else:
        median_cadence = np.nan
        large_gaps = 0
        largest_gap = np.nan

    total = len(df)

    result = {
        "kepid": kepid,
        "observations": total,
        "missing_time": int(time_values.isna().sum()),
        "missing_flux": int(flux_values.isna().sum()),
        "nonfinite_time": int((~valid_time).sum()),
        "nonfinite_flux": int((~valid_flux).sum()),
        "valid_time_and_flux": int(valid_both.sum()),
        "quality_zero": int(good_quality.sum()),
        "quality_nonzero": int(nonzero_quality.sum()),
        "quality_missing": int(quality.isna().sum()),
        "quality_zero_percent": round(
            good_quality.sum() / total * 100, 2
        ) if total else np.nan,
        "duplicate_timestamps": int(duplicate_times),
        "median_cadence_days": median_cadence,
        "large_time_gaps": int(large_gaps),
        "largest_time_gap_days": largest_gap
    }

    results.append(result)

    print(f"\nKIC {kepid}")
    print("Observations:", total)
    print("Valid time and flux:", valid_both.sum())
    print("Quality zero:", good_quality.sum())
    print("Quality nonzero:", nonzero_quality.sum())
    print("Missing flux:", flux_values.isna().sum())
    print("Duplicate timestamps:", duplicate_times)
    print("Large time gaps:", large_gaps)

summary = pd.DataFrame(results)

summary.to_csv(OUTPUT_FILE, index=False)

print("\n===== FINAL SUMMARY =====")
print("Stars analysed:", len(summary))
print("Total observations:", summary["observations"].sum())
print("Total missing flux values:", summary["missing_flux"].sum())
print("Total duplicate timestamps:",
      summary["duplicate_timestamps"].sum())
print("Total large time gaps:", summary["large_time_gaps"].sum())

print("\nSummary saved to:", OUTPUT_FILE)


# ==========================================
# QUALITY POLICY COMPARISON FOR ALL 20 STARS
# ==========================================

import lightkurve as lk

comparison_results = []

print("\n===== QUALITY POLICY COMPARISON: ALL STARS =====")

for file_path in csv_files:

    kepid = int(file_path.stem.split("_")[1])
    df = pd.read_csv(file_path)

    quality = pd.to_numeric(
        df["quality"], errors="coerce"
    ).to_numpy(dtype=float)

    flux = pd.to_numeric(
        df["flux"], errors="coerce"
    ).to_numpy(dtype=float)

    valid = np.isfinite(flux) & np.isfinite(quality)

    quality_values = quality[valid].astype(np.int64)

    for policy in ["none", "hard", "hardest"]:

        mask = lk.KeplerQualityFlags.create_quality_mask(
            quality_values,
            bitmask=policy
        )

        retained = mask
        excluded = ~mask

        comparison_results.append({
            "kepid": kepid,
            "policy": policy,
            "valid_observations": int(valid.sum()),
            "retained_observations": int(retained.sum()),
            "excluded_observations": int(excluded.sum()),
            "retained_percentage": round(
                retained.mean() * 100, 2
            )
        })

comparison_df = pd.DataFrame(comparison_results)

comparison_df.to_csv(
    OUTPUT_FILE.parent / "quality_policy_comparison_all_stars.csv",
    index=False
)

print("\n===== POLICY SUMMARY =====")

print(
    comparison_df.groupby("policy")[
        ["retained_observations",
         "excluded_observations",
         "retained_percentage"]
    ].mean().round(2)
)

print("\nIndividual star results:")
print(comparison_df.to_string(index=False))

print("\nSaved: quality_policy_comparison_all_stars.csv")

