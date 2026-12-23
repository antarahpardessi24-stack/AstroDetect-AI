
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"

INPUT_FILE = DATA_DIR / "individual_event_features.csv"

OUTPUT_FILE = DATA_DIR / "event_consistency_report.csv"

df = pd.read_csv(INPUT_FILE)

results = []

for signal_id, group in df.groupby("kepoi_name"):

    depths = group["event_depth_ppm"].dropna().to_numpy()

    if len(depths) == 0:
        continue

    median_depth = np.median(depths)

    mad = np.median(
        np.abs(depths - median_depth)
    )

    positive_fraction = np.mean(depths > 0)

    negative_fraction = np.mean(depths < 0)

    results.append({
        "kepoi_name": signal_id,
        "kepid": int(group["kepid"].iloc[0]),
        "event_count": len(depths),
        "median_depth_ppm": median_depth,
        "mean_depth_ppm": np.mean(depths),
        "std_depth_ppm": np.std(depths, ddof=1) if len(depths) > 1 else np.nan,
        "mad_depth_ppm": mad,
        "positive_event_fraction": positive_fraction,
        "negative_event_fraction": negative_fraction,
        "depth_consistency_ratio": (
            mad / abs(median_depth)
            if median_depth != 0 else np.nan
        )
    })

summary = pd.DataFrame(results)

# Preliminary review flags, not scientific classifications
summary["review_status"] = np.select(
    [
        summary["event_count"] < 5,
        summary["median_depth_ppm"] <= 0,
        summary["positive_event_fraction"] < 0.7,
        summary["depth_consistency_ratio"] > 0.5
    ],
    [
        "INSUFFICIENT_EVENTS",
        "NON_POSITIVE_MEDIAN_DEPTH",
        "INCONSISTENT_DEPTH_SIGN",
        "HIGH_DEPTH_VARIABILITY"
    ],
    default="REQUIRES_SCIENTIFIC_REVIEW"
)

summary.to_csv(OUTPUT_FILE, index=False)

print("\n===== EVENT CONSISTENCY REPORT =====")

print(summary.round(3).to_string(index=False))

print("\n===== REVIEW STATUS COUNTS =====")

print(summary["review_status"].value_counts())

print("\nTotal signals:", len(summary))

print("Total measured events:", summary["event_count"].sum())

print("\nSaved to:", OUTPUT_FILE)

print("\nEvent consistency report completed!")
