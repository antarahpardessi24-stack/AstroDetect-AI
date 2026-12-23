
import time
from pathlib import Path

import lightkurve as lk
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
AVAILABILITY_FILE = BASE_DIR / "data" / "processed" / "lightcurve_availability.csv"
OUTPUT_DIR = BASE_DIR / "data" / "raw" / "lightcurves"
SUMMARY_FILE = BASE_DIR / "data" / "processed" / "retry_summary.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

availability = pd.read_csv(AVAILABILITY_FILE)
results = []

for _, row in availability.iterrows():
    kepid = int(row["kepid"])
    output_file = OUTPUT_DIR / f"KIC_{kepid}_long_cadence.csv"

    if output_file.exists() and output_file.stat().st_size > 1000:
        print(f"SKIPPING KIC {kepid}: CSV already exists")
        results.append({"kepid": kepid, "status": "Already available"})
        continue

    print(f"\nDownloading KIC {kepid}...")

    success = False
    error_message = ""

    for attempt in range(1, 3):
        try:
            search = lk.search_lightcurve(
                f"KIC {kepid}",
                mission="Kepler",
                author="Kepler",
                exptime=1800
            )

            if len(search) == 0:
                raise ValueError("No long-cadence products found")

            collection = search.download_all(
                download_dir=str(OUTPUT_DIR),
                quality_bitmask="default"
            )

            if collection is None or len(collection) == 0:
                raise ValueError("No light curves downloaded")

            lightcurve = collection.stitch()
            df = lightcurve.to_pandas().reset_index()

            df.to_csv(output_file, index=False)

            print(f"SUCCESS: KIC {kepid} — {len(df)} observations")
            success = True
            break

        except Exception as error:
            error_message = str(error)
            print(f"Attempt {attempt} failed: {error_message}")
            time.sleep(5)

    results.append({
        "kepid": kepid,
        "status": "Downloaded" if success else "Failed",
        "error": error_message
    })

    time.sleep(2)

pd.DataFrame(results).to_csv(SUMMARY_FILE, index=False)

print("\nRecovery process completed.")
print(f"Summary saved to: {SUMMARY_FILE}")
