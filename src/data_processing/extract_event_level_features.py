
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
LIGHTCURVE_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"

INPUT_FILE = DATA_DIR / "astrodetect_pilot_signal_dataset.csv"
OUTPUT_FILE = DATA_DIR / "individual_event_features_all_signals.csv"

signals = pd.read_csv(INPUT_FILE)

all_events = []

print("\n===== ALL-SIGNAL EVENT EXTRACTION =====")

for _, row in signals.iterrows():

    signal_id = row["kepoi_name"]
    kepid = int(row["kepid"])

    period = row["koi_period"]
    epoch = row["koi_time0bk"]
    duration_hours = row["koi_duration"]

    if (
        pd.isna(period)
        or pd.isna(epoch)
        or pd.isna(duration_hours)
        or period <= 0
        or duration_hours <= 0
    ):
        print(f"Invalid ephemeris: {signal_id}")
        continue

    duration_days = duration_hours / 24

    file_path = (
        LIGHTCURVE_DIR /
        f"KIC_{kepid}_long_cadence.csv"
    )

    if not file_path.exists():
        print(f"Missing light curve: {signal_id}")
        continue

    lc = pd.read_csv(file_path)

    time = pd.to_numeric(
        lc["time"], errors="coerce"
    ).to_numpy()

    flux = pd.to_numeric(
        lc["flux"], errors="coerce"
    ).to_numpy()

    valid = (
        np.isfinite(time)
        & np.isfinite(flux)
        & (flux > 0)
    )

    time = time[valid]
    flux = flux[valid]

    order = np.argsort(time)

    time = time[order]
    flux = flux[order]

    first_n = int(np.ceil(
        (time.min() - epoch) / period
    ))

    last_n = int(np.floor(
        (time.max() - epoch) / period
    ))

    event_count = 0

    for n in range(first_n, last_n + 1):

        center = epoch + n * period
        relative_time = time - center

        transit_mask = (
            np.abs(relative_time)
            <= duration_days / 2
        )

        baseline_mask = (
            (np.abs(relative_time) >= 1.5 * duration_days)
            & (np.abs(relative_time) <= 4 * duration_days)
        )

        transit_flux = flux[transit_mask]
        baseline_flux = flux[baseline_mask]

        if (
            len(transit_flux) < 1
            or len(baseline_flux) < 3
        ):
            continue

        transit_median = np.median(transit_flux)
        baseline_median = np.median(baseline_flux)

        if baseline_median <= 0:
            continue

        depth_ppm = (
            (baseline_median - transit_median)
            / baseline_median
        ) * 1_000_000

        event_count += 1

        all_events.append({
            "kepoi_name": signal_id,
            "kepid": kepid,
            "target_label": row["target_label"],
            "event_number": n,
            "transit_center": center,
            "transit_observations": len(transit_flux),
            "baseline_observations": len(baseline_flux),
            "transit_median_flux": transit_median,
            "baseline_median_flux": baseline_median,
            "event_depth_ppm": depth_ppm,
            "transit_flux_std": np.std(transit_flux)
        })

    print(f"{signal_id}: {event_count} events measured")

event_df = pd.DataFrame(all_events)

if event_df.empty:
    raise ValueError("No usable transit events were extracted.")

event_df.to_csv(OUTPUT_FILE, index=False)

print("\n===== EXTRACTION SUMMARY =====")

print("Total event records:", len(event_df))

print("Unique signals:", event_df["kepoi_name"].nunique())

print("Unique stars:", event_df["kepid"].nunique())

print("\nEvents per signal:")

print(
    event_df.groupby("kepoi_name").size().to_string()
)

print("\nSaved to:", OUTPUT_FILE)

print("\nAll-signal event extraction completed!")
