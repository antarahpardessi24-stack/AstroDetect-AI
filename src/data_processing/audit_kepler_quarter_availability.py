
import pandas as pd
import lightkurve as lk
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

PILOT = ROOT / "data/processed/astrodetect_final_pilot_dataset.csv"
OUTPUT = ROOT / "data/processed/kepler_quarter_availability.csv"

pilot = pd.read_csv(PILOT)
kepids = sorted(pilot["kepid"].dropna().unique())

results = []

for i, kepid in enumerate(kepids, start=1):

    print(f"\n[{i}/{len(kepids)}] Checking KIC {kepid}")

    try:
        search_result = lk.search_lightcurve(
            f"KIC {kepid}",
            mission="Kepler",
            author="Kepler",
            exptime=1800
        )

        quarters = []

        if len(search_result) > 0:
            quarters = sorted(
                set(str(value) for value in search_result.table["mission"])
            )

        results.append({
            "kepid": kepid,
            "available_products": len(search_result),
            "available_quarters": "; ".join(quarters),
            "quarters_missing_from_q0_q17": "; ".join(
                f"Q{q:02d}"
                for q in range(18)
                if f"Quarter {q:02d}" not in quarters
            ),
            "status": "SUCCESS"
        })

        print("Available products:", len(search_result))
        print("Quarters:", ", ".join(quarters))

    except Exception as error:
        results.append({
            "kepid": kepid,
            "available_products": 0,
            "available_quarters": "",
            "quarters_missing_from_q0_q17": "",
            "status": f"ERROR: {error}"
        })
        print("Error:", error)

report = pd.DataFrame(results)
report.to_csv(OUTPUT, index=False)

print("\n===== QUARTER AVAILABILITY SUMMARY =====")
print(report.to_string(index=False))
print("\nStars checked:", len(report))
print("Successful:", (report["status"] == "SUCCESS").sum())
print("Saved:", OUTPUT)
