
import pandas as pd
import numpy as np
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[2]

CATALOGUE = ROOT / "data/processed/signal_level_dataset.csv"
LIGHTCURVE_DIR = ROOT / "data/raw/lightcurves"
OUTPUT = ROOT / "data/processed/sparse_event_diagnostics.csv"

TARGET_KEPID = 6462874

signals = pd.read_csv(CATALOGUE)
signals = signals[signals["kepid"] == TARGET_KEPID]

files = list(LIGHTCURVE_DIR.glob(f"*{TARGET_KEPID}*.csv"))

if not files:
    raise FileNotFoundError(f"No light curve found for KIC {TARGET_KEPID}")

lc = pd.read_csv(files[0])
lc["time"] = pd.to_numeric(lc["time"], errors="coerce")
lc["flux"] = pd.to_numeric(lc["flux"], errors="coerce")
lc = lc.dropna(subset=["time", "flux"]).sort_values("time")

time = lc["time"].to_numpy()
cadence_minutes = np.median(np.diff(time)) * 24 * 60

print(f"KIC {TARGET_KEPID}")
print(f"Light curve file: {files[0].name}")
print(f"Observations: {len(time)}")
print(f"Time range: {time.min():.5f} to {time.max():.5f} BKJD")
print(f"Median cadence: {cadence_minutes:.2f} minutes")

# Identify unusually large gaps
gaps = np.diff(time)
large_gap_indices = np.where(gaps > 5 * np.median(gaps))[0]

print(f"\nGaps greater than 5x median cadence: {len(large_gap_indices)}")
if len(large_gap_indices):
    largest = sorted(
        [(gaps[i], time[i], time[i + 1]) for i in large_gap_indices],
        reverse=True
    )[:10]

    print("\nLargest gaps (days):")
    for gap, start, end in largest:
        print(f"{start:.5f} -> {end:.5f}: {gap:.3f} days")

results = []

for _, signal in signals.iterrows():

    epoch = signal["koi_time0bk"]
    period = signal["koi_period"]
    duration_hours = signal["koi_duration"]

    if pd.isna(epoch) or pd.isna(period) or period <= 0:
        continue

    half_duration_days = duration_hours / 24 / 2

    first_cycle = math.ceil((time.min() - epoch) / period)
    last_cycle = math.floor((time.max() - epoch) / period)

    for cycle in range(first_cycle, last_cycle + 1):

        centre = epoch + cycle * period

        left = np.searchsorted(time, centre - half_duration_days)
        right = np.searchsorted(time, centre + half_duration_days)

        points_inside = right - left

        nearest_index = np.searchsorted(time, centre)

        nearby_indices = [
            i for i in [nearest_index - 1, nearest_index]
            if 0 <= i < len(time)
        ]

        nearest_offset_minutes = min(
            abs(time[i] - centre) * 24 * 60
            for i in nearby_indices
        )

        results.append({
            "kepoi_name": signal["kepoi_name"],
            "kepid": TARGET_KEPID,
            "cycle": cycle,
            "predicted_transit_centre_bkjd": centre,
            "nearest_observation_offset_minutes": nearest_offset_minutes,
            "points_inside_transit": points_inside,
            "transit_duration_hours": duration_hours,
            "adequately_sampled_3plus": points_inside >= 3
        })

report = pd.DataFrame(results)

report.to_csv(OUTPUT, index=False)

print("\n===== SIGNAL SUMMARY =====")

for name, group in report.groupby("kepoi_name"):
    print(f"\n{name}")
    print("Predicted events:", len(group))
    print("Events with zero points:", (group["points_inside_transit"] == 0).sum())
    print("Events with 3+ points:", group["adequately_sampled_3plus"].sum())
    print("Median points inside transit:", group["points_inside_transit"].median())

    print("\nEvents with the fewest observations:")
    print(
        group.sort_values(
            ["points_inside_transit", "nearest_observation_offset_minutes"],
            ascending=[True, False]
        ).head(15).to_string(index=False)
    )

print("\nSaved:", OUTPUT)
print("Sparse-event inspection completed!")
