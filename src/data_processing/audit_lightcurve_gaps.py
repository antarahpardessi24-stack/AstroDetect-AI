
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIGHTCURVE_DIR = ROOT / "data/raw/lightcurves"
PILOT_FILE = ROOT / "data/processed/astrodetect_final_pilot_dataset.csv"

OUTPUT = ROOT / "data/processed/lightcurve_gap_audit.csv"

pilot = pd.read_csv(PILOT_FILE)
kepids = sorted(pilot["kepid"].dropna().unique())

results = []

for kepid in kepids:

    files = list(LIGHTCURVE_DIR.glob(f"*{kepid}*.csv"))

    if not files:
        print(f"Missing: KIC {kepid}")
        continue

    df = pd.read_csv(files[0])
    time = pd.to_numeric(df["time"], errors="coerce").dropna()
    time = np.sort(time.unique())

    if len(time) < 2:
        continue

    gaps = np.diff(time)
    cadence = np.median(gaps)

    large_gaps = gaps[gaps > 5 * cadence]

    largest_indices = np.argsort(gaps)[::-1][:5]

    results.append({
        "kepid": kepid,
        "observations": len(time),
        "start_bkjd": time.min(),
        "end_bkjd": time.max(),
        "median_cadence_minutes": cadence * 1440,
        "total_gaps_over_5x_cadence": len(large_gaps),
        "largest_gap_days": gaps.max(),
        "total_days_in_large_gaps": large_gaps.sum(),
        "large_gap_fraction_of_baseline": large_gaps.sum() / (time.max() - time.min()),
        "top_5_gaps_days": "; ".join(
            f"{gaps[i]:.2f}" for i in largest_indices
        )
    })

report = pd.DataFrame(results)
report = report.sort_values("largest_gap_days", ascending=False)

report.to_csv(OUTPUT, index=False)

print("\n===== LIGHT CURVE GAP AUDIT =====")
print("Stars checked:", len(report))
print(report.to_string(index=False))
print("\nSaved:", OUTPUT)
