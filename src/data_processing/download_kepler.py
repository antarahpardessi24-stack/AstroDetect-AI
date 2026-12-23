import lightkurve as lk
import pandas as pd
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)


def download_kepler_lightcurve(target_id):

    print(f"\nSearching Kepler data for KIC {target_id}...")

    search_result = lk.search_lightcurve(
        f"KIC {target_id}",
        mission="Kepler",
        cadence="long",
        author="Kepler"
    )

    if len(search_result) == 0:
        print("No Kepler light-curve data found.")
        return

    print(f"Available observations: {len(search_result)}")

    lightcurves = search_result.download_all()

    if lightcurves is None:
        print("Download failed.")
        return

    # Combine available quarters
    lc = lightcurves.stitch()

    # Convert astronomical measurements into a DataFrame
    df = pd.DataFrame({
        "time": lc.time.value,
        "flux": lc.flux.value,
        "flux_err": lc.flux_err.value,
        "quality": lc.quality
    })

    # Remove invalid flux observations
    df = df.dropna(subset=["time", "flux"])

    # Save dataset
    output_file = RAW_DATA_DIR / f"KIC_{target_id}_raw.csv"
    df.to_csv(output_file, index=False)

    print("\nDownload successful!")
    print(f"Target ID: {target_id}")
    print(f"Total observations: {len(df)}")
    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    download_kepler_lightcurve(11904151)