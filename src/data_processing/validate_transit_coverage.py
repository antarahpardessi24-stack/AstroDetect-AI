
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
LIGHTCURVE_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"

INPUT_FILE = DATA_DIR / "astrodetect_pilot_signal_dataset.csv"
OUTPUT_FILE = DATA_DIR / "transit_coverage_summary.csv"

signals = pd.read_csv(INPUT_FILE)

results = []

print("\n===== TRANSIT COVERAGE VALIDATION =====")

for _, row in signals.iterrows():

    kepid = int(row["kepid"])
    signal_id = row["kepoi_name"]

    period = row["koi_period"]
    epoch = row["koi_time0bk"]
    duration_hours = row["koi_duration"]

    file_path = (
        LIGHTCURVE_DIR / f"KIC_{kepid}_long_cadence.csv"
    )

    if not file_path.exists():
        print(f"Missing light curve for KIC {kepid}")
        continue

    if (
        pd.isna(period)
        or pd.isna(epoch)
        or pd.isna(duration_hours)
        or period <= 0
        or duration_hours <= 0
    ):
        print(f"Invalid ephemeris for {signal_id}")
        continue

    lc = pd.read_csv(file_path)

    time = pd.to_numeric(lc["time"], errors="coerce")
    flux = pd.to_numeric(lc["flux"], errors="coerce")

    valid = (
        np.isfinite(time)
        & np.isfinite(flux)
    )

    time = time[valid].to_numpy()

    if len(time) == 0:
        continue

    time = np.sort(time)

    start = time.min()
    end = time.max()

    duration_days = duration_hours / 24

    # Calculate predicted transit centers inside the data range
    first_n = int(np.ceil((start - epoch) / period))
    last_n = int(np.floor((end - epoch) / period))

    if first_n <= last_n:
        transit_numbers = np.arange(first_n, last_n + 1)

        transit_centers = (
            epoch + transit_numbers * period
        )
    else:
        transit_centers = np.array([])

    points_per_event = []

    for center in transit_centers:

        in_window = (
            np.abs(time - center)
            <= duration_days / 2
        )

        points_per_event.append(
            int(in_window.sum())
        )

    observed_events = sum(
        count >= 1 for count in points_per_event
    )

    well_sampled_events = sum(
        count >= 3 for count in points_per_event
    )

    total_transit_points = sum(points_per_event)

    results.append({
        "kepoi_name": signal_id,
        "kepid": kepid,
        "period_days": period,
        "duration_hours": duration_hours,
        "lightcurve_start": start,
        "lightcurve_end": end,
        "predicted_events_in_range": len(transit_centers),
        "events_with_observations": observed_events,
        "events_with_3plus_points": well_sampled_events,
        "total_points_near_transits": total_transit_points,
        "mean_points_per_event": (
            np.mean(points_per_event)
            if points_per_event else 0
        ),
        "event_coverage_fraction": (
            observed_events / len(transit_centers)
            if len(transit_centers) else 0
        )
    })

    print(
        f"{signal_id}: "
        f"{len(transit_centers)} predicted events, "
        f"{observed_events} observed, "
        f"{well_sampled_events} with 3+ points"
    )

summary = pd.DataFrame(results)

summary.to_csv(OUTPUT_FILE, index=False)

print("\n===== COVERAGE SUMMARY =====")

print("Signals checked:", len(summary))

print(
    "Total predicted events:",
    summary["predicted_events_in_range"].sum()
)

print(
    "Events with observations:",
    summary["events_with_observations"].sum()
)

print(
    "Events with 3+ observations:",
    summary["events_with_3plus_points"].sum()
)

print("\nFull signal-level results:")

print(summary.to_string(index=False))

print("\nSaved to:", OUTPUT_FILE)

print("\nTransit coverage validation completed!")
