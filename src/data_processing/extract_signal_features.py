
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
LIGHTCURVE_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"

INPUT_FILE = DATA_DIR / "astrodetect_pilot_signal_dataset.csv"
OUTPUT_FILE = DATA_DIR / "signal_specific_features.csv"

signals = pd.read_csv(INPUT_FILE)

results = []

print("\n===== SIGNAL-SPECIFIC FEATURE EXTRACTION =====")

for _, row in signals.iterrows():

    signal_id = row["kepoi_name"]
    kepid = int(row["kepid"])

    period = row["koi_period"]
    epoch = row["koi_time0bk"]
    duration_hours = row["koi_duration"]

    file_path = (
        LIGHTCURVE_DIR / f"KIC_{kepid}_long_cadence.csv"
    )

    if not file_path.exists():
        print(f"Missing light curve: {signal_id}")
        continue

    if (
        pd.isna(period)
        or pd.isna(epoch)
        or pd.isna(duration_hours)
        or period <= 0
        or duration_hours <= 0
    ):
        print(f"Invalid ephemeris: {signal_id}")
        continue

    lc = pd.read_csv(file_path)

    time = pd.to_numeric(lc["time"], errors="coerce").to_numpy()
    flux = pd.to_numeric(lc["flux"], errors="coerce").to_numpy()

    valid = (
        np.isfinite(time)
        & np.isfinite(flux)
        & (flux > 0)
    )

    time = time[valid]
    flux = flux[valid]

    if len(time) == 0:
        continue

    order = np.argsort(time)
    time = time[order]
    flux = flux[order]

    duration_days = duration_hours / 24

    # Calculate orbital phase relative to the catalogue epoch
    phase_time = (
        (time - epoch + period / 2) % period
    ) - period / 2

    in_transit = (
        np.abs(phase_time) <= duration_days / 2
    )

    out_of_transit = (
        np.abs(phase_time) >= duration_days * 1.5
    )

    transit_flux = flux[in_transit]
    baseline_flux = flux[out_of_transit]

    if len(transit_flux) == 0 or len(baseline_flux) == 0:
        print(f"Insufficient transit data: {signal_id}")
        continue

    median_transit_flux = np.median(transit_flux)
    median_baseline_flux = np.median(baseline_flux)

    estimated_depth_ppm = (
        (median_baseline_flux - median_transit_flux)
        / median_baseline_flux
    ) * 1_000_000

    # Identify individual predicted transit events
    first_n = int(np.ceil((time.min() - epoch) / period))
    last_n = int(np.floor((time.max() - epoch) / period))

    event_depths = []
    observed_events = 0

    for n in range(first_n, last_n + 1):

        center = epoch + n * period

        distance = np.abs(time - center)

        event_mask = distance <= duration_days / 2

        baseline_mask = (
            (distance >= duration_days * 1.5)
            & (distance <= duration_days * 4)
        )

        event_flux = flux[event_mask]
        local_baseline = flux[baseline_mask]

        if len(event_flux) == 0:
            continue

        observed_events += 1

        if len(local_baseline) < 3:
            continue

        local_depth = (
            (np.median(local_baseline) - np.median(event_flux))
            / np.median(local_baseline)
        ) * 1_000_000

        event_depths.append(local_depth)

    event_depths = np.asarray(event_depths)

    results.append({
        "kepoi_name": signal_id,
        "kepid": kepid,
        "target_label": row["target_label"],
        "period_days": period,
        "duration_hours": duration_hours,
        "transit_observations": len(transit_flux),
        "baseline_observations": len(baseline_flux),
        "median_transit_flux": median_transit_flux,
        "median_baseline_flux": median_baseline_flux,
        "estimated_depth_ppm": estimated_depth_ppm,
        "transit_flux_std": np.std(transit_flux),
        "observed_events": observed_events,
        "events_with_local_baseline": len(event_depths),
        "median_event_depth_ppm": (
            np.median(event_depths)
            if len(event_depths) else np.nan
        ),
        "event_depth_std_ppm": (
            np.std(event_depths)
            if len(event_depths) else np.nan
        ),
        "positive_depth_event_fraction": (
            np.mean(event_depths > 0)
            if len(event_depths) else np.nan
        )
    })

    print(
        f"{signal_id}: "
        f"{len(transit_flux)} transit observations, "
        f"{observed_events} observed events, "
        f"estimated depth {estimated_depth_ppm:.2f} ppm"
    )

feature_df = pd.DataFrame(results)

feature_df.to_csv(OUTPUT_FILE, index=False)

print("\n===== EXTRACTION SUMMARY =====")

print("Signals processed:", len(feature_df))
print("Unique stars:", feature_df["kepid"].nunique())

print("\nMissing values:")
print(feature_df.isna().sum())

print("\nExtracted features:")
print(feature_df.columns.tolist())

print("\nSaved to:", OUTPUT_FILE)

print("\nSignal feature extraction completed!")
