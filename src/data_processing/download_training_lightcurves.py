
import pandas as pd
import lightkurve as lk
from pathlib import Path
import time

BASE_DIR = Path(__file__).resolve().parents[2]

AVAILABILITY_PATH = (
    BASE_DIR / "data/processed/lightcurve_availability.csv"
)

RAW_DIR = BASE_DIR / "data/raw/lightcurves"
OUTPUT_PATH = (
    BASE_DIR / "data/processed/download_summary.csv"
)

RAW_DIR.mkdir(parents=True, exist_ok=True)

# Load the 20 previously checked stars
availability = pd.read_csv(AVAILABILITY_PATH)

available_stars = availability[
    availability["available"] == True
].copy()

results = []

print("\n===== DOWNLOADING KEPLER LIGHT CURVES =====")

for _, row in available_stars.iterrows():

    kepid = int(row["kepid"])
    label = row["koi_disposition"]

    print(f"\nProcessing KIC {kepid} | {label}")

    try:
        # Search only Kepler long-cadence products
        search_result = lk.search_lightcurve(
            f"KIC {kepid}",
            mission="Kepler",
            author="Kepler",
            exptime=1800
        )

        if len(search_result) == 0:
            print("No long-cadence products found.")

            results.append({
                "kepid": kepid,
                "label": label,
                "status": "NO_LONG_CADENCE_DATA",
                "observations": 0
            })
            continue

        print("Products found:", len(search_result))

        # Download available long-cadence products
        collection = search_result.download_all(
            download_dir=str(RAW_DIR),
            quality_bitmask="default"
        )

        if collection is None or len(collection) == 0:
            raise ValueError("No light curves downloaded")

        # Combine available quarters into one light curve
        lightcurve = collection.stitch()

        # Convert to a DataFrame
        data = lightcurve.to_pandas().reset_index()
        data = data.rename(columns={"time": "time"})

        # Save the combined light curve
        output_file = RAW_DIR / f"KIC_{kepid}_long_cadence.csv"
        data.to_csv(output_file, index=False)

        observations = len(data)

        print("Observations:", observations)
        print("Saved:", output_file)

        results.append({
            "kepid": kepid,
            "label": label,
            "status": "SUCCESS",
            "products_downloaded": len(collection),
            "observations": observations,
            "file": str(output_file)
        })

    except Exception as error:
        print("Download error:", error)

        results.append({
            "kepid": kepid,
            "label": label,
            "status": "ERROR",
            "observations": 0,
            "error": str(error)
        })

    time.sleep(0.5)

# Save download report
report = pd.DataFrame(results)
report.to_csv(OUTPUT_PATH, index=False)

print("\n===== DOWNLOAD SUMMARY =====")
print(report["status"].value_counts().to_string())

print("\nSuccessful downloads:",
      (report["status"] == "SUCCESS").sum())

print("Total stars processed:", len(report))
print("Total observations:",
      report["observations"].sum())

print("\nSummary saved:", OUTPUT_PATH)
