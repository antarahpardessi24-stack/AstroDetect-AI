
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
LIGHTCURVE_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"

INPUT_FILE = DATA_DIR / "astrodetect_pilot_signal_dataset.csv"

df = pd.read_csv(INPUT_FILE)

print("\n===== SIGNAL EPHEMERIS INSPECTION =====")

columns = [
    "kepoi_name",
    "kepid",
    "koi_disposition",
    "koi_period",
    "koi_time0bk",
    "koi_duration",
    "koi_depth"
]

for _, row in df[columns].iterrows():

    kepid = int(row["kepid"])

    lightcurve_file = (
        LIGHTCURVE_DIR / f"KIC_{kepid}_long_cadence.csv"
    )

    if not lightcurve_file.exists():
        print(f"\nMissing light curve: KIC {kepid}")
        continue

    lc = pd.read_csv(lightcurve_file)

    time = pd.to_numeric(lc["time"], errors="coerce")
    flux = pd.to_numeric(lc["flux"], errors="coerce")

    valid = time.notna() & flux.notna()

    time = time[valid]

    print("\n--------------------------------")
    print("Signal:", row["kepoi_name"])
    print("KIC:", kepid)
    print("Catalogue disposition:", row["koi_disposition"])
    print("Orbital period:", row["koi_period"], "days")
    print("Catalogue epoch:", row["koi_time0bk"], "days")
    print("Transit duration:", row["koi_duration"], "hours")
    print("Transit depth:", row["koi_depth"], "ppm")

    print("Light curve start:", time.min())
    print("Light curve end:", time.max())
    print("Observation count:", len(time))

    epoch = row["koi_time0bk"]
    period = row["koi_period"]

    if pd.notna(epoch) and pd.notna(period) and period > 0:

        first_transit = epoch + (
            (time.min() - epoch) // period
        ) * period

        last_transit = epoch + (
            (time.max() - epoch) // period
        ) * period

        print("First predicted transit in range:", first_transit)
        print("Last predicted transit in range:", last_transit)

print("\nEphemeris inspection completed!")
