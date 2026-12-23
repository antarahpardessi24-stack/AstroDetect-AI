
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIGHTCURVE_DIR = ROOT / "data/raw/lightcurves"

PILOT = pd.read_csv(
    ROOT / "data/processed/astrodetect_final_pilot_dataset.csv"
)

results = []

for kepid in sorted(PILOT["kepid"].dropna().unique()):

    files = sorted(LIGHTCURVE_DIR.glob(f"*{kepid}*.csv"))

    if not files:
        print(f"NO FILE: KIC {kepid}")
        continue

    for file in files:

        df = pd.read_csv(file)

        if "time" not in df.columns or "flux" not in df.columns:
            print(f"Missing time/flux columns: {file.name}")
            continue

        time = pd.to_numeric(df["time"], errors="coerce")
        flux = pd.to_numeric(df["flux"], errors="coerce")

        valid_time = time.notna()
        valid_flux = valid_time & flux.notna()

        unique_times = time[valid_time].nunique()
        valid_times = time[valid_flux].nunique()

        sorted_times = np.sort(time[valid_time].unique())

        if len(sorted_times) > 1:
            gaps = np.diff(sorted_times)
            cadence = np.median(gaps)
            large_gaps = gaps[gaps > 5 * cadence]
            largest_gap = gaps.max()
        else:
            cadence = np.nan
            large_gaps = []
            largest_gap = np.nan

        results.append({
            "kepid": kepid,
            "filename": file.name,
            "file_size_kb": round(file.stat().st_size / 1024, 2),
            "rows": len(df),
            "valid_time_rows": int(valid_time.sum()),
            "valid_flux_rows": int(valid_flux.sum()),
            "unique_timestamps": unique_times,
            "unique_timestamps_with_valid_flux": valid_times,
            "median_cadence_minutes": cadence * 1440,
            "gaps_over_5x": len(large_gaps),
            "largest_gap_days": largest_gap
        })

report = pd.DataFrame(results)

output = ROOT / "data/processed/lightcurve_file_consistency.csv"
report.to_csv(output, index=False)

print("\n===== LIGHT CURVE FILE CONSISTENCY =====")
print("Files inspected:", len(report))
print(report.to_string(index=False))
print("\nSaved:", output)
