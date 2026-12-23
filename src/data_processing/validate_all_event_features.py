
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"

INPUT_FILE = (
    DATA_DIR / "individual_event_features_all_signals.csv"
)

OUTPUT_FILE = (
    DATA_DIR / "all_signal_event_quality_report.csv"
)

df = pd.read_csv(INPUT_FILE)

# Require at least 3 observations inside each transit
df["event_usable"] = (
    (df["transit_observations"] >= 3)
    & (df["baseline_observations"] >= 3)
    & np.isfinite(df["event_depth_ppm"])
)

results = []

for signal_id, group in df.groupby("kepoi_name"):

    usable = group[group["event_usable"]]

    depths = usable["event_depth_ppm"].dropna().to_numpy()

    if len(depths) > 0:

        median_depth = np.median(depths)

        mad = np.median(
            np.abs(depths - median_depth)
        )

        positive_fraction = np.mean(depths > 0)

        negative_fraction = np.mean(depths < 0)

        depth_variability = (
            mad / abs(median_depth)
            if median_depth != 0 else np.nan
        )

    else:

        median_depth = np.nan
        mad = np.nan
        positive_fraction = np.nan
        negative_fraction = np.nan
        depth_variability = np.nan

    results.append({
        "kepoi_name": signal_id,
        "kepid": int(group["kepid"].iloc[0]),
        "total_extracted_events": len(group),
        "usable_events_3plus_points": len(usable),
        "events_below_3_points": len(group) - len(usable),
        "usable_event_fraction": (
            len(usable) / len(group)
            if len(group) else np.nan
        ),
        "median_depth_ppm": median_depth,
        "mad_depth_ppm": mad,
        "positive_event_fraction": positive_fraction,
        "negative_event_fraction": negative_fraction,
        "depth_variability_ratio": depth_variability
    })

summary = pd.DataFrame(results)

def assign_status(row):

    if row["usable_events_3plus_points"] < 5:
        return "INSUFFICIENT_USABLE_EVENTS"

    if pd.isna(row["median_depth_ppm"]):
        return "NO_VALID_DEPTH_MEASUREMENTS"

    if row["median_depth_ppm"] <= 0:
        return "NON_POSITIVE_MEDIAN_DEPTH"

    if row["positive_event_fraction"] < 0.7:
        return "INCONSISTENT_DEPTH_SIGN"

    if row["depth_variability_ratio"] > 0.5:
        return "HIGH_DEPTH_VARIABILITY"

    return "REQUIRES_SCIENTIFIC_REVIEW"

summary["review_status"] = summary.apply(
    assign_status,
    axis=1
)

summary.to_csv(OUTPUT_FILE, index=False)

print("\n===== ALL-SIGNAL EVENT QUALITY REPORT =====")

print("Signals analysed:", len(summary))

print("Total extracted events:", len(df))

print(
    "Events with 3+ transit observations:",
    int(df["event_usable"].sum())
)

print(
    "Events with fewer than 3 transit observations:",
    int((~df["event_usable"]).sum())
)

print("\n===== SIGNAL-WISE SUMMARY =====")

print(summary.round(3).to_string(index=False))

print("\n===== REVIEW STATUS COUNTS =====")

print(summary["review_status"].value_counts())

print("\nSaved to:", OUTPUT_FILE)

print("\nEvent quality validation completed!")
