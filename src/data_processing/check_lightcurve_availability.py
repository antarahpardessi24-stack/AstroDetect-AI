
import pandas as pd
import lightkurve as lk
from pathlib import Path
import time

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_PATH = BASE_DIR / "data/processed/koi_training_candidates.csv"
OUTPUT_PATH = BASE_DIR / "data/processed/lightcurve_availability.csv"

# Load eligible training signals
df = pd.read_csv(INPUT_PATH)

# Get one row per unique host star
stars = (
    df.groupby("kepid", as_index=False)
    .agg(koi_disposition=("koi_disposition", "first"))
)

# Select 10 unique stars from each class
confirmed = stars[
    stars["koi_disposition"] == "CONFIRMED"
].sample(n=10, random_state=42)

false_positive = stars[
    stars["koi_disposition"] == "FALSE POSITIVE"
].sample(n=10, random_state=42)

sample = pd.concat(
    [confirmed, false_positive],
    ignore_index=True
)

results = []

print("\n===== KEPLER LIGHT CURVE AVAILABILITY =====")

for _, row in sample.iterrows():
    kepid = int(row["kepid"])
    label = row["koi_disposition"]

    try:
        search_result = lk.search_lightcurve(
            f"KIC {kepid}",
            mission="Kepler"
        )

        available = len(search_result) > 0

        results.append({
            "kepid": kepid,
            "koi_disposition": label,
            "available": available,
            "available_products": len(search_result)
        })

        status = "AVAILABLE" if available else "NOT FOUND"

        print(f"KIC {kepid} | {label} | {status} | "
              f"Products: {len(search_result)}")

    except Exception as error:
        results.append({
            "kepid": kepid,
            "koi_disposition": label,
            "available": False,
            "available_products": 0,
            "error": str(error)
        })

        print(f"KIC {kepid} | ERROR: {error}")

    time.sleep(0.5)

# Save availability report
report = pd.DataFrame(results)
report.to_csv(OUTPUT_PATH, index=False)

print("\n===== SUMMARY =====")
print("Stars checked:", len(report))
print("Available:", report["available"].sum())
print("Not available:", (~report["available"]).sum())

print("\nSaved:", OUTPUT_PATH)
