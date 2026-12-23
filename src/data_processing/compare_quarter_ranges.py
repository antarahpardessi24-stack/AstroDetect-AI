
import pandas as pd
import numpy as np
import lightkurve as lk
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

PILOT = ROOT / "data/processed/astrodetect_final_pilot_dataset.csv"
LIGHTCURVE_DIR = ROOT / "data/raw/lightcurves"
OUTPUT = ROOT / "data/processed/quarter_gap_comparison.csv"

pilot = pd.read_csv(PILOT)
kepids = sorted(pilot["kepid"].dropna().unique())

results = []

for i, kepid in enumerate(kepids, start=1):

    print(f"\n[{i}/{len(kepids)}] KIC {kepid}")

    files = list(LIGHTCURVE_DIR.glob(f"*{int(kepid)}*.csv"))

    if not files:
        print("Existing CSV missing.")
        continue

    df = pd.read_csv(files[0])
    csv_time = pd.to_numeric(df["time"], errors="coerce")
    csv_time = np.sort(csv_time.dropna().unique())

    if len(csv_time) == 0:
        print("No valid timestamps.")
        continue

    try:
        search = lk.search_lightcurve(
            f"KIC {int(kepid)}",
            mission="Kepler",
            author="Kepler",
            exptime=1800
        )

        print("Quarter products found:", len(search.table))

        for j, row in enumerate(search.table):

            quarter = str(row["mission"])

            try:
                product = search[j].download()

                if product is None:
                    raise ValueError("Download returned no light curve.")

                product_time = np.asarray(
                    product.time.value, dtype=float
                )
                product_time = product_time[np.isfinite(product_time)]

                if len(product_time) == 0:
                    raise ValueError("No valid product timestamps.")

                start = float(np.min(product_time))
                end = float(np.max(product_time))

                points = int(
                    np.sum((csv_time >= start) & (csv_time <= end))
                )

                results.append({
                    "kepid": int(kepid),
                    "quarter": quarter,
                    "product_start_bkjd": start,
                    "product_end_bkjd": end,
                    "product_observations": len(product_time),
                    "csv_observations_in_range": points,
                    "product_has_csv_observations": points > 0,
                    "status": "SUCCESS"
                })

            except Exception as e:
                print(f"  Could not inspect {quarter}: {e}")

                results.append({
                    "kepid": int(kepid),
                    "quarter": quarter,
                    "product_start_bkjd": np.nan,
                    "product_end_bkjd": np.nan,
                    "product_observations": 0,
                    "csv_observations_in_range": 0,
                    "product_has_csv_observations": False,
                    "status": f"ERROR: {str(e)[:150]}"
                })

    except Exception as e:
        print("Search failed:", e)

report = pd.DataFrame(results)
report.to_csv(OUTPUT, index=False)

successful = report[report["status"] == "SUCCESS"]

print("\n===== QUARTER AND CSV RANGE COMPARISON =====")
print("Products inspected:", len(report))
print("Successfully inspected:", len(successful))
print(
    "Products with CSV observations:",
    successful["product_has_csv_observations"].sum()
)
print(
    "Products without CSV observations:",
    (~successful["product_has_csv_observations"]).sum()
)

print("\nProducts without matching CSV observations:")
print(
    successful[
        ~successful["product_has_csv_observations"]
    ].to_string(index=False)
)

print("\nDownload/inspection errors:")
print(report[report["status"] != "SUCCESS"].to_string(index=False))

print("\nSaved:", OUTPUT)
