
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIGHTCURVE_DIR = ROOT / "data/raw/lightcurves"

TARGETS = [6462874, 4815520, 5026023]

for kepid in TARGETS:

    files = list(LIGHTCURVE_DIR.glob(f"*{kepid}*.csv"))

    if not files:
        print(f"File not found: KIC {kepid}")
        continue

    df = pd.read_csv(files[0])
    time = pd.to_numeric(df["time"], errors="coerce").dropna()
    time = np.sort(time.unique())

    gaps = np.diff(time)
    cadence = np.median(gaps)

    # Inspect gaps larger than 5 times the median cadence
    indices = np.where(gaps > 5 * cadence)[0]

    print(f"\n{'=' * 65}")
    print(f"KIC {kepid}")
    print(f"Median cadence: {cadence * 1440:.2f} minutes")
    print(f"Number of large gaps: {len(indices)}")

    gap_records = []

    for i in indices:
        gap_records.append({
            "gap_start_bkjd": time[i],
            "gap_end_bkjd": time[i + 1],
            "gap_days": gaps[i],
            "gap_cadences": gaps[i] / cadence
        })

    gap_report = pd.DataFrame(gap_records)
    gap_report = gap_report.sort_values(
        "gap_days", ascending=False
    )

    print("\nLargest gaps:")
    print(gap_report.head(15).to_string(index=False))

    print("\nGap distribution:")
    print(gap_report["gap_days"].describe().to_string())

print("\nMajor gap inspection completed.")
