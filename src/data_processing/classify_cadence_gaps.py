
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIGHTCURVE_DIR = ROOT / "data/raw/lightcurves"
OUTPUT = ROOT / "data/processed/cadence_gap_classification.csv"

EXPECTED_CADENCE = 29.424 / (60 * 24)
THRESHOLD = EXPECTED_CADENCE * 1.5

results = []

files = sorted(LIGHTCURVE_DIR.glob("KIC_*_long_cadence.csv"))

for file in files:
    kepid = file.stem.split("_")[1]

    df = pd.read_csv(file)
    time = pd.to_numeric(df["time"], errors="coerce")
    time = np.sort(time.dropna().unique())

    gaps = np.diff(time)
    indices = np.where(gaps > THRESHOLD)[0]

    for idx in indices:
        gap = gaps[idx]

        results.append({
            "kepid": kepid,
            "gap_start_bkjd": time[idx],
            "gap_end_bkjd": time[idx + 1],
            "gap_days": gap,
            "estimated_missing_cadences": max(
                round(gap / EXPECTED_CADENCE) - 1, 0
            ),
            "gap_type": (
                "VERY_LARGE_GAP" if gap > 30
                else "LARGE_GAP" if gap > 1
                else "SHORT_GAP"
            )
        })

report = pd.DataFrame(results)
report.to_csv(OUTPUT, index=False)

print("\n===== GAP CLASSIFICATION =====")
print("Total gaps:", len(report))

if not report.empty:
    print("\nGap categories:")
    print(report["gap_type"].value_counts())

    print("\nLargest 15 gaps:")
    print(
        report.sort_values("gap_days", ascending=False)
        .head(15)
        .to_string(index=False)
    )

print("\nSaved:", OUTPUT)
