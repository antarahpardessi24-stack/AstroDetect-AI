
import pandas as pd
import requests
from io import StringIO
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "data" / "external"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

url = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"

query = """
SELECT kepid, kepoi_name, kepler_name,
koi_disposition, koi_pdisposition, koi_score,
koi_period, koi_time0bk, koi_duration,
koi_depth, koi_prad, koi_steff
FROM cumulative
"""

print("Connecting to NASA Exoplanet Archive...")

try:
    response = requests.get(
        url,
        params={"query": query, "format": "csv"},
        timeout=90
    )

    response.raise_for_status()

    df = pd.read_csv(StringIO(response.text))

    output_file = OUTPUT_DIR / "kepler_koi_catalogue.csv"
    df.to_csv(output_file, index=False)

    print("\nDownload successful!")
    print("Total records:", len(df))

    print("\nDisposition distribution:")
    print(df["koi_disposition"].value_counts())

    print("\nSaved to:", output_file)

except Exception as error:
    print("\nDownload failed:", error)

    if "response" in locals():
        print("Server response:", response.text[:1000])
