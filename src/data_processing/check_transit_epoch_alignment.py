
import pandas as pd
import numpy as np
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[2]

CATALOGUE = ROOT / "data/processed/signal_level_dataset.csv"
LIGHTCURVE_DIR = ROOT / "data/raw/lightcurves"
OUTPUT = ROOT / "data/processed/transit_epoch_alignment.csv"

signals = pd.read_csv(CATALOGUE)

# Only inspect the 20 stars in our pilot dataset
pilot = pd.read_csv(
    ROOT / "data/processed/astrodetect_final_pilot_dataset.csv"
)

pilot_ids = pilot["kepid"].dropna().unique()
signals = signals[signals["kepid"].isin(pilot_ids)].copy()

results = []

for kepid, group in signals.groupby("kepid"):

    files = list(LIGHTCURVE_DIR.glob(f"*{kepid}*.csv"))

    if not files:
        print(f"Missing light curve for KIC {kepid}")
        continue

    file = files[0]
    lc = pd.read_csv(file)

    lc["time"] = pd.to_numeric(lc["time"], errors="coerce")
    lc["flux"] = pd.to_numeric(lc["flux"], errors="coerce")

    lc = lc.dropna(subset=["time", "flux"])
    lc = lc.sort_values("time")

    time = lc["time"].to_numpy()

    if len(time) == 0:
        continue

    cadence = np.median(np.diff(time))
    t_min, t_max = time.min(), time.max()

    for _, signal in group.iterrows():

        epoch = signal["koi_time0bk"]
        period = signal["koi_period"]
        duration_hours = signal["koi_duration"]

        if pd.isna(epoch) or pd.isna(period) or period <= 0:
            continue

        duration_days = duration_hours / 24

        first_cycle = math.ceil((t_min - epoch) / period)
        last_cycle = math.floor((t_max - epoch) / period)

        offsets = []
        in_transit_counts = []
        coverage_counts = []

        for cycle in range(first_cycle, last_cycle + 1):

            centre = epoch + cycle * period

            if centre < t_min or centre > t_max:
                continue

            nearest_index = np.argmin(np.abs(time - centre))
            nearest_offset = abs(time[nearest_index] - centre)

            in_transit = np.abs(time - centre) <= duration_days / 2

            # Local window spanning twice the transit duration
            local = np.abs(time - centre) <= duration_days

            offsets.append(nearest_offset * 24 * 60)
            in_transit_counts.append(in_transit.sum())
            coverage_counts.append(local.sum())

        if not offsets:
            continue

        results.append({
            "kepoi_name": signal["kepoi_name"],
            "kepid": kepid,
            "period_days": period,
            "duration_hours": duration_hours,
            "predicted_events": len(offsets),
            "median_nearest_cadence_minutes": np.median(offsets),
            "max_nearest_cadence_minutes": np.max(offsets),
            "events_with_zero_in_transit_points": sum(
                count == 0 for count in in_transit_counts
            ),
            "events_with_3plus_in_transit_points": sum(
                count >= 3 for count in in_transit_counts
            ),
            "median_in_transit_points": np.median(in_transit_counts),
            "median_local_window_points": np.median(coverage_counts),
            "median_cadence_minutes": cadence * 24 * 60
        })

report = pd.DataFrame(results)

report.to_csv(OUTPUT, index=False)

print("\n===== TRANSIT EPOCH ALIGNMENT =====")
print("Signals checked:", len(report))
print("Unique stars:", report["kepid"].nunique())

print("\n")
print(report.to_string(index=False))

print("\nSaved:", OUTPUT)
print("\nAlignment check completed!")
