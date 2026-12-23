
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIGHTCURVE_DIR = ROOT / "data/raw/lightcurves"
OUTPUT = ROOT / "data/processed/final_cadence_gap_audit.csv"

EXPECTED_CADENCE_DAYS = 29.424 / (60 * 24)
GAP_THRESHOLD = 1.5 * EXPECTED_CADENCE_DAYS

results = []

files = sorted(LIGHTCURVE_DIR.glob("KIC_*_long_cadence.csv"))

for i, file in enumerate(files, start=1):

    kepid = file.stem.replace(
        "KIC_", ""
    ).replace("_long_cadence", "")

    print(f"[{i}/{len(files)}] Auditing KIC {kepid}")

    df = pd.read_csv(file)

    time = pd.to_numeric(
        df["time"], errors="coerce"
    ).dropna().to_numpy()

    time = np.sort(np.unique(time))

    if len(time) < 2:
        print("Insufficient timestamps.")
        continue

    differences = np.diff(time)

    gaps = differences[differences > GAP_THRESHOLD]

    missing_cadences = np.maximum(
        np.rint(gaps / EXPECTED_CADENCE_DAYS).astype(int) - 1,
        0
    )

    results.append({
        "kepid": kepid,
        "total_timestamps": len(time),
        "baseline_days": round(time[-1] - time[0], 3),
        "median_cadence_minutes": round(
            np.median(differences) * 24 * 60, 3
        ),
        "large_gap_count": len(gaps),
        "largest_gap_days": round(
            np.max(gaps) if len(gaps) else 0, 3
        ),
        "estimated_missing_cadences": int(
            missing_cadences.sum()
        ),
        "gap_threshold_days": round(GAP_THRESHOLD, 5)
    })

report = pd.DataFrame(results)
report.to_csv(OUTPUT, index=False)

print("\n===== FINAL CADENCE GAP AUDIT =====")
print(report.to_string(index=False))

print("\nTotal stars audited:", len(report))
print("Total large gaps:", report["large_gap_count"].sum())
print(
    "Estimated missing cadences:",
    report["estimated_missing_cadences"].sum()
)

print("\nSaved:", OUTPUT)
