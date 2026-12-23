
import pandas as pd
import numpy as np

from pathlib import Path
from scipy.stats import skew, kurtosis

# Project folders
PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Find all 20 downloaded light curves
csv_files = sorted(INPUT_DIR.glob("KIC_*_long_cadence.csv"))

all_features = []

print("\n===== ASTRODETECT AI FEATURE EXTRACTION =====")

for file_path in csv_files:

    try:
        df = pd.read_csv(file_path)

        # Check required columns
        if "flux" not in df.columns or "time" not in df.columns:
            print(f"SKIPPED: {file_path.name} - missing columns")
            continue

        flux = pd.to_numeric(df["flux"], errors="coerce")
        time_values = pd.to_numeric(df["time"], errors="coerce")

        # Remove invalid observations
        valid = np.isfinite(flux) & np.isfinite(time_values)
        flux = flux[valid].to_numpy()
        time_values = time_values[valid].to_numpy()

        if len(flux) < 10:
            print(f"SKIPPED: {file_path.name} - insufficient data")
            continue

        # Normalize flux using its median
        median_flux = np.median(flux)

        if median_flux == 0:
            print(f"SKIPPED: {file_path.name} - invalid median flux")
            continue

        normalized_flux = flux / median_flux

        # Extract statistical features
        features = {
            "kepid": int(file_path.stem.split("_")[1]),
            "observations": len(normalized_flux),
            "time_span_days": np.ptp(time_values),
            "mean_flux": np.mean(normalized_flux),
            "median_flux": np.median(normalized_flux),
            "std_flux": np.std(normalized_flux),
            "min_flux": np.min(normalized_flux),
            "max_flux": np.max(normalized_flux),
            "flux_range": np.ptp(normalized_flux),
            "median_absolute_deviation": np.median(
                np.abs(normalized_flux - np.median(normalized_flux))
            ),
            "variability_ppm": np.std(normalized_flux) * 1_000_000,
            "skewness": skew(normalized_flux),
            "kurtosis": kurtosis(normalized_flux),
        }

        all_features.append(features)

        print(
            f"SUCCESS: KIC {features['kepid']} - "
            f"{features['observations']} observations"
        )

    except Exception as error:
        print(f"ERROR: {file_path.name} - {error}")

# Save combined feature dataset
if all_features:
    feature_df = pd.DataFrame(all_features)

    output_file = OUTPUT_DIR / "kepler_features.csv"
    feature_df.to_csv(output_file, index=False)

    print("\n===== FEATURE EXTRACTION SUMMARY =====")
    print(f"Stars processed: {len(feature_df)}")
    print(f"Features extracted: {len(feature_df.columns)}")
    print(f"Dataset shape: {feature_df.shape}")
    print(f"Saved to: {output_file}")

else:
    print("No features extracted. Please check the input files.")
