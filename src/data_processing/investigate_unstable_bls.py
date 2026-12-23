
import pandas as pd
import numpy as np

from pathlib import Path
from astropy.timeseries import BoxLeastSquares

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = (
    OUTPUT_DIR / "unstable_bls_peak_analysis.csv"
)

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

UNSTABLE_STARS = [
    12058204,
    5026023,
    5872139,
    9328864,
    9396760
]

QUALITY_POLICIES = [
    "none",
    "quality_zero"
]

MINIMUM_PERIOD = 1.0
MAXIMUM_PERIOD = 50.0

NUMBER_OF_PERIODS = 10000

DURATION_HOURS = np.array(
    [1, 2, 3, 4, 5, 6, 8, 10, 12, 15]
)

DURATIONS_DAYS = DURATION_HOURS / 24

frequencies = np.linspace(
    1 / MAXIMUM_PERIOD,
    1 / MINIMUM_PERIOD,
    NUMBER_OF_PERIODS
)

periods = 1 / frequencies

all_results = []

print("=" * 55)
print("UNSTABLE BLS PEAK INVESTIGATION")
print("=" * 55)


# --------------------------------------------------
# PROCESS FIVE UNSTABLE STARS
# --------------------------------------------------

for kepid in UNSTABLE_STARS:

    file_path = (
        INPUT_DIR /
        f"KIC_{kepid}_long_cadence.csv"
    )

    print(f"\nProcessing KIC {kepid}")

    if not file_path.exists():

        print("Light curve file not found.")
        continue

    try:

        df = pd.read_csv(file_path)

        df["time"] = pd.to_numeric(
            df["time"], errors="coerce"
        )

        df["flux"] = pd.to_numeric(
            df["flux"], errors="coerce"
        )

        df["quality"] = pd.to_numeric(
            df["quality"], errors="coerce"
        )

        df = df.dropna(
            subset=["time", "flux", "quality"]
        )

        df = df[df["flux"] > 0]

        df = (
            df.sort_values("time")
            .drop_duplicates(subset="time")
            .reset_index(drop=True)
        )

        for policy in QUALITY_POLICIES:

            if policy == "quality_zero":

                selected = df[
                    df["quality"] == 0
                ].copy()

            else:

                selected = df.copy()

            if len(selected) < 100:
                continue

            time_values = (
                selected["time"].to_numpy()
            )

            flux_values = (
                selected["flux"].to_numpy()
            )

            flux_values = (
                flux_values / np.median(flux_values)
            ) - 1

            model = BoxLeastSquares(
                time_values,
                flux_values
            )

            result = model.power(
                periods,
                DURATIONS_DAYS,
                objective="snr"
            )

            # Find top five distinct period peaks
            power = np.asarray(result.power)

            order = np.argsort(power)[::-1]

            selected_peaks = []

            for index in order:

                candidate_period = float(
                    result.period[index]
                )

                # Avoid selecting nearly identical periods
                if any(
                    abs(candidate_period - p) / p < 0.01
                    for p in selected_peaks
                ):
                    continue

                selected_peaks.append(
                    candidate_period
                )

                row = {
                    "kepid": kepid,
                    "quality_policy": policy,
                    "peak_rank": len(selected_peaks),
                    "period_days": candidate_period,
                    "duration_hours": (
                        float(result.duration[index]) * 24
                    ),
                    "depth_ppm": (
                        float(result.depth[index]) * 1_000_000
                    ),
                    "bls_power": float(power[index]),
                    "transit_time": float(
                        result.transit_time[index]
                    )
                }

                all_results.append(row)

                if len(selected_peaks) == 5:
                    break

            print(f"\nPolicy: {policy}")

            for row in [
                r for r in all_results
                if r["kepid"] == kepid
                and r["quality_policy"] == policy
            ]:

                print(
                    f"Peak {row['peak_rank']}: "
                    f"Period={row['period_days']:.5f} d | "
                    f"Duration={row['duration_hours']:.1f} h | "
                    f"Power={row['bls_power']:.5f}"
                )

    except Exception as error:

        print(
            f"Error processing KIC {kepid}: {error}"
        )


# --------------------------------------------------
# SAVE RESULTS
# --------------------------------------------------

if all_results:

    results_df = pd.DataFrame(all_results)

    results_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\n===== INVESTIGATION SUMMARY =====")

    print(
        "Stars processed:",
        results_df["kepid"].nunique()
    )

    print(
        "Total peaks:",
        len(results_df)
    )

    print(
        "Saved to:",
        OUTPUT_FILE
    )

else:

    print("No results generated.")

print("\nInvestigation completed.")
