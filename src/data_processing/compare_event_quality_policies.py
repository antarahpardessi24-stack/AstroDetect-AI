
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
LIGHTCURVE_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"

INPUT_FILE = DATA_DIR / "astrodetect_pilot_signal_dataset.csv"

EVENT_OUTPUT = DATA_DIR / "event_quality_policy_comparison.csv"
SUMMARY_OUTPUT = DATA_DIR / "event_quality_policy_summary.csv"

signals = pd.read_csv(INPUT_FILE)

all_results = []

print("\n===== EVENT QUALITY POLICY COMPARISON =====")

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

    file_path = (
        LIGHTCURVE_DIR /
        f"KIC_{kepid}_long_cadence.csv"
    )

    if not file_path.exists():
        print(f"Missing light curve: {signal_id}")
        continue

    lc = pd.read_csv(file_path)

    required = ["time", "flux", "quality"]

    if not all(column in lc.columns for column in required):
        print(f"Missing required columns: {signal_id}")
        continue

    time = pd.to_numeric(
        lc["time"], errors="coerce"
    ).to_numpy()

    flux = pd.to_numeric(
        lc["flux"], errors="coerce"
    ).to_numpy()

    quality = pd.to_numeric(
        lc["quality"], errors="coerce"
    ).to_numpy()

    valid = (
        np.isfinite(time)
        & np.isfinite(flux)
        & (flux > 0)
        & np.isfinite(quality)
    )

    time = time[valid]
    flux = flux[valid]
    quality = quality[valid].astype(np.int64)

    order = np.argsort(time)

    time = time[order]
    flux = flux[order]
    quality = quality[order]

    duration_days = duration_hours / 24

    first_n = int(np.ceil(
        (time.min() - epoch) / period
    ))

    last_n = int(np.floor(
        (time.max() - epoch) / period
    ))

    policies = {
        "all_valid": np.ones(len(time), dtype=bool),
        "quality_zero": quality == 0
    }

    signal_event_count = 0

    for n in range(first_n, last_n + 1):

        center = epoch + n * period

        relative_time = time - center

        transit_window = (
            np.abs(relative_time) <= duration_days / 2
        )

        baseline_window = (
            (np.abs(relative_time) >= 1.5 * duration_days)
            & (np.abs(relative_time) <= 4 * duration_days)
        )

        signal_event_count += 1

        for policy_name, policy_mask in policies.items():

            transit_mask = transit_window & policy_mask
            baseline_mask = baseline_window & policy_mask

            transit_flux = flux[transit_mask]
            baseline_flux = flux[baseline_mask]

            enough_data = (
                len(transit_flux) >= 3
                and len(baseline_flux) >= 3
            )

            if enough_data:

                transit_median = np.median(transit_flux)
                baseline_median = np.median(baseline_flux)

                if baseline_median > 0:

                    depth_ppm = (
                        (baseline_median - transit_median)
                        / baseline_median
                    ) * 1_000_000

                else:
                    transit_median = np.nan
                    baseline_median = np.nan
                    depth_ppm = np.nan

            else:
                transit_median = np.nan
                baseline_median = np.nan
                depth_ppm = np.nan

            all_results.append({
                "kepoi_name": signal_id,
                "kepid": kepid,
                "event_number": n,
                "transit_center": center,
                "quality_policy": policy_name,
                "transit_observations": len(transit_flux),
                "baseline_observations": len(baseline_flux),
                "transit_median_flux": transit_median,
                "baseline_median_flux": baseline_median,
                "event_depth_ppm": depth_ppm,
                "event_usable": enough_data and np.isfinite(depth_ppm)
            })

    print(
        f"{signal_id}: {signal_event_count} predicted events compared"
    )

event_df = pd.DataFrame(all_results)

if event_df.empty:
    raise ValueError("No event records were generated.")

event_df.to_csv(EVENT_OUTPUT, index=False)

summary_rows = []

for (signal_id, policy), group in event_df.groupby(
    ["kepoi_name", "quality_policy"]
):

    usable = group.loc[
        group["event_usable"],
        "event_depth_ppm"
    ].dropna()

    depths = usable.to_numpy()

    if len(depths):

        median_depth = np.median(depths)

        mad = np.median(
            np.abs(depths - median_depth)
        )

        positive_fraction = np.mean(depths > 0)

    else:
        median_depth = np.nan
        mad = np.nan
        positive_fraction = np.nan

    summary_rows.append({
        "kepoi_name": signal_id,
        "quality_policy": policy,
        "predicted_events": len(group),
        "usable_events": len(depths),
        "usable_event_fraction": (
            len(depths) / len(group)
        ),
        "median_depth_ppm": median_depth,
        "mad_depth_ppm": mad,
        "positive_event_fraction": positive_fraction
    })

summary = pd.DataFrame(summary_rows)

summary.to_csv(SUMMARY_OUTPUT, index=False)

print("\n===== QUALITY POLICY SUMMARY =====")

print(
    summary.round(3).to_string(index=False)
)

print("\n===== OVERALL POLICY TOTALS =====")

print(
    summary.groupby("quality_policy")[
        ["predicted_events", "usable_events"]
    ].sum()
)

print("\nDetailed events saved to:", EVENT_OUTPUT)
print("Summary saved to:", SUMMARY_OUTPUT)

print("\nEvent quality comparison completed!")
