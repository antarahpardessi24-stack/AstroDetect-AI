
import pandas as pd
import requests
from io import StringIO
from pathlib import Path
import time

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "data" / "external"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://keplerebs.villanova.edu/"

all_tables = []

print("Downloading Kepler Eclipsing Binary Catalogue...")

try:
    for page in range(1, 60):

        response = requests.get(
            BASE_URL,
            params={"page": page},
            timeout=60,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        response.raise_for_status()

        tables = pd.read_html(StringIO(response.text))

        # Catalogue table
        table = tables[0]

        all_tables.append(table)

        print(
            f"Page {page}/59 downloaded: "
            f"{len(table)} records"
        )

        time.sleep(0.3)

    # Combine all pages
    eb_df = pd.concat(
        all_tables,
        ignore_index=True
    )

    # Clean column names
    eb_df.columns = [
        str(col).strip().replace("/", "_")
        for col in eb_df.columns
    ]

    # Save catalogue
    output_file = OUTPUT_DIR / "kepler_eb_catalogue.csv"

    eb_df.to_csv(output_file, index=False)

    print("\n===== DOWNLOAD SUMMARY =====")
    print("Total records:", len(eb_df))
    print("Unique stars:", eb_df["KIC_EPIC"].nunique())
    print("Columns:", eb_df.columns.tolist())
    print("Saved to:", output_file)

except Exception as error:
    print("\nDownload failed:", error)
