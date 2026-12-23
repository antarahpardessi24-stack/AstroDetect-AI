
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DECISION_FILE = ROOT / "data/processed/pilot_coverage_decisions.csv"
LIGHTCURVE_DIR = ROOT / "data/raw/lightcurves"
OUTPUT_FILE = ROOT / "data/processed/retained_star_quality.csv"

decisions = pd.read_csv(DECISION_FILE)

retained = decisions[
    decisions["coverage_status"] == "RETAIN_FOR_PILOT_REVIEW"
]

results = []

for kepid in retained["kepid"]:

    file = LIGHTCURVE_DIR / f"KIC_{kepid}_long_cadence.csv"

    if not file.exists():
        results.append({
            "kepid": kepid,
            "file_exists": False
        })
        continue

    df = pd.read_csv(file)

    flux = pd.to_numeric(df["flux"], errors="coerce")
    time = pd.to_numeric(df["time"], errors="coerce")

    valid = time.notna() & flux.notna() & np.isfinite(flux)

    results.append({
        "kepid": kepid,
        "file_exists": True,
        "total_observations": len(df),
        "valid_observations": int(valid.sum()),
        "invalid_observations": int((~valid).sum()),
        "valid_percentage": round(valid.mean() * 100, 2),
        "flux_median": flux[valid].median(),
        "flux_std": flux[valid].std(),
        "time_start_bkjd": time.min(),
        "time_end_bkjd": time.max()
    })

report = pd.DataFrame(results)
report.to_csv(OUTPUT_FILE, index=False)

print("\n===== RETAINED STAR QUALITY REPORT =====")
print(report.to_string(index=False))

print("\nTotal stars inspected:", len(report))
print("Files found:", int(report["file_exists"].sum()))

print("\nSaved:", OUTPUT_FILE)
