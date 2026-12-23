
import pandas as pd
import numpy as np
import time

from pathlib import Path
from astropy.timeseries import BoxLeastSquares

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = (
    OUTPUT_DIR / "kepler_bls_optimized_comparison.csv"
)

# --------------------------------------------------
# BLS CONFIGURATION
# --------------------------------------------------

QUALITY_POLICIES = ["none", "quality_zero"]

MINIMUM_PERIOD = 1.0
MAXIMUM_PERIOD = 50.0

# Controlled frequency resolution
NUMBER_OF_PERIODS = 3000

DURATION_HOURS = np.array(
    [1, 2, 3, 4, 5, 6, 8, 10, 12, 15]
)

DURATIONS_DAYS = DURATION_HOURS / 24

all_results = []

csv_files = sorted(
    INPUT_DIR.glob("KIC_*_long_cadence.csv")
)

total_stars = len(csv_files)

print("=" * 55)
print("ASTRODETECT AI - OPTIMIZED BLS EXPERIMENT")
print("=" * 55)

print("Stars found:", total_stars)
print("Period range:", MINIMUM_PERIOD, "-", MAXIMUM_PERIOD)
print("Period trials:", NUMBER_OF_PERIODS)
print("Transit durations:", DURATION_HOURS, "hours")


# --------------------------------------------------
# GENERATE CONTROLLED PERIOD GRID
# --------------------------------------------------

frequencies = np.linspace(
    1 / MAXIMUM_PERIOD,
    1 / MINIMUM_PERIOD,
    NUMBER_OF_PERIODS
)

periods = 1 / frequencies

print("Period grid generated:", len(periods))


# --------------------------------------------------
# PROCESS LIGHT CURVES
# --------------------------------------------------

start_time = time.time()

for star_number, file_path in enumerate(
    csv_files, start=1
):

    kepid = int(file_path.stem.split("_")[1])

    print(
        f"\n[{star_number}/{total_stars}] "
        f"Processing KIC {kepid}",
        flush=True
    )

    try:

        df = pd.read_csv(file_path)

        required_columns = [
            "time",
            "flux",
            "quality"
        ]

        if not all(
            col in df.columns
            for col in required_columns
        ):
            print("Missing required columns. Skipping.")
            continue

        # Convert columns to numeric
        df["time"] = pd.to_numeric(
            df["time"], errors="coerce"
        )

        df["flux"] = pd.to_numeric(
            df["flux"], errors="coerce"
        )

        df["quality"] = pd.to_numeric(
            df["quality"], errors="coerce"
        )

        # Remove invalid observations
        df = df.dropna(
            subset=["time", "flux", "quality"]
        )

        df = df[df["flux"] > 0]

        df = (
            df.sort_values("time")
            .drop_duplicates(subset="time")
            .reset_index(drop=True)
        )

        # --------------------------------------------------
        # QUALITY POLICY COMPARISON
        # --------------------------------------------------

        for policy in QUALITY_POLICIES:

            if policy == "quality_zero":

                selected = df[
                    df["quality"] == 0
                ].copy()

            else:

                selected = df.copy()

            if len(selected) < 100:

                print(
                    f"{policy}: insufficient observations"
                )
                continue

            time_values = selected[
                "time"
            ].to_numpy()

            flux_values = selected[
                "flux"
            ].to_numpy()

            # Normalize flux
            median_flux = np.median(flux_values)

            if not np.isfinite(median_flux) or median_flux <= 0:
                continue

            flux_values = (
                flux_values / median_flux
            ) - 1

            # --------------------------------------------------
            # BLS MODEL
            # --------------------------------------------------

            model = BoxLeastSquares(
                time_values,
                flux_values
            )

            result = model.power(
                periods,
                DURATIONS_DAYS,
                objective="snr"
            )

            # Find strongest result
            best_index = np.nanargmax(
                result.power
            )

            best_period = float(
                result.period[best_index]
            )

            best_duration = float(
                result.duration[best_index]
            )

            best_depth = float(
                result.depth[best_index]
            )

            best_power = float(
                result.power[best_index]
            )

            best_transit_time = float(
                result.transit_time[best_index]
            )

            # --------------------------------------------------
            # SAVE RESULT
            # --------------------------------------------------

            row = {
                "kepid": kepid,
                "quality_policy": policy,
                "observations": len(selected),
                "best_period_days": best_period,
                "transit_duration_hours": (
                    best_duration * 24
                ),
                "transit_depth_ppm": (
                    best_depth * 1_000_000
                ),
                "bls_power": best_power,
                "transit_time": best_transit_time,
                "period_grid_size": len(periods),
                "duration_at_grid_boundary": (
                    np.isclose(
                        best_duration,
                        np.max(DURATIONS_DAYS)
                    )
                )
            }

            all_results.append(row)

            print(
                f"  {policy}: "
                f"Period={best_period:.5f} d | "
                f"Duration={best_duration * 24:.1f} h | "
                f"Depth={best_depth * 1_000_000:.2f} ppm | "
                f"Power={best_power:.5f}",
                flush=True
            )

    except Exception as error:

        print(
            f"Error processing KIC {kepid}: {error}",
            flush=True
        )


# --------------------------------------------------
# SAVE EXPERIMENT RESULTS
# --------------------------------------------------

if all_results:

    results_df = pd.DataFrame(all_results)

    results_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    elapsed_time = time.time() - start_time

    print("\n" + "=" * 55)
    print("BLS EXPERIMENT SUMMARY")
    print("=" * 55)

    print(
        "Stars processed:",
        results_df["kepid"].nunique()
    )

    print(
        "Total results:",
        len(results_df)
    )

    print(
        "Duration boundary results:",
        results_df[
            "duration_at_grid_boundary"
        ].sum()
    )

    print(
        "Quality policy distribution:"
    )

    print(
        results_df["quality_policy"].value_counts()
    )

    print(
        f"Total processing time: {elapsed_time:.2f} seconds"
    )

    print(
        "\nResults saved to:",
        OUTPUT_FILE
    )

else:

    print("No BLS results generated.")

print("\nBLS experiment completed.")

