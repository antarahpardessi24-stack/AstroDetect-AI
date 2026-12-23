
import pandas as pd
import numpy as np
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[2]

CATALOGUE = (
    ROOT / "data/processed/signal_level_dataset.csv"
)

LIGHTCURVE_DIR = ROOT / "data/raw/lightcurves"

signals = pd.read_csv(CATALOGUE)

results = []

print("\n===== KEPLER TIME REFERENCE VALIDATION =====")

for kepid, group in signals.groupby("kepid"):

    files = list(
        LIGHTCURVE_DIR.glob(f"*{kepid}*.csv")
    )

    if not files:
        print(f"KIC {kepid}: LIGHT CURVE FILE NOT FOUND")
        continue

    lightcurve = None
    selected_file = None

    for file in files:
        candidate = pd.read_csv(file)

        if "time" in candidate.columns:
            lightcurve = candidate
            selected_file = file
            break

    if lightcurve is None:
        print(f"KIC {kepid}: No time column found")
        continue

    time = pd.to_numeric(
        lightcurve["time"], errors="coerce"
    ).dropna()

    time = time.sort_values()

    t_min = time.min()
    t_max = time.max()

    for _, signal in group.iterrows():

        epoch = signal["koi_time0bk"]
        period = signal["koi_period"]

        if pd.isna(epoch) or pd.isna(period) or period <= 0:
            continue

        first_cycle = math.ceil(
            (t_min - epoch) / period
        )

        last_cycle = math.floor(
            (t_max - epoch) / period
        )

        events_in_range = max(
            0, last_cycle - first_cycle + 1
        )

        results.append({
            "kepoi_name": signal["kepoi_name"],
            "kepid": kepid,
            "lightcurve_file": selected_file.name,
            "time_min": t_min,
            "time_max": t_max,
            "catalogue_epoch_bkjd": epoch,
            "period_days": period,
            "predicted_events_in_range": events_in_range,
            "time_values_look_like_bkjd": (
                0 < t_min < 10000
                and 0 < t_max < 10000
            )
        })

report = pd.DataFrame(results)

print("\nSignals checked:", len(report))
print(
    "Unique stars checked:",
    report["kepid"].nunique() if not report.empty else 0
)

if not report.empty:

    print("\n===== TIME RANGE AND EPOCH CHECK =====")

    print(
        report[
            [
                "kepoi_name",
                "kepid",
                "time_min",
                "time_max",
                "catalogue_epoch_bkjd",
                "period_days",
                "predicted_events_in_range"
            ]
        ].to_string(index=False)
    )

    print("\n===== SUMMARY =====")

    print(
        "Time values within expected BKJD numeric range:",
        report["time_values_look_like_bkjd"].all()
    )

    print(
        "Signals with predicted events in observation range:",
        (report["predicted_events_in_range"] > 0).sum()
    )

    output = (
        ROOT / "data/processed/time_reference_validation.csv"
    )

    report.to_csv(output, index=False)

    print("\nReport saved to:", output)

print("\nTime reference validation completed.")
