
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

INPUT = ROOT / "data/processed/astrodetect_final_pilot_dataset.csv"

df = pd.read_csv(INPUT)

feature_names = [
    "observations",
    "time_span_days",
    "mean_flux",
    "median_flux",
    "std_flux",
    "min_flux",
    "max_flux",
    "flux_range",
    "median_absolute_deviation",
    "variability_ppm",
    "skewness",
    "kurtosis"
]

print("\n===== DUPLICATE FEATURE COMPARISON =====")

all_identical = True

for name in feature_names:
    col_x = f"{name}_x"
    col_y = f"{name}_y"

    if col_x not in df.columns or col_y not in df.columns:
        print(f"{name}: missing pair")
        all_identical = False
        continue

    x = df[col_x]
    y = df[col_y]

    identical = np.allclose(
        x.to_numpy(dtype=float),
        y.to_numpy(dtype=float),
        equal_nan=True
    )

    print(f"{name}: {'IDENTICAL' if identical else 'DIFFERENT'}")

    if not identical:
        all_identical = False
        differences = (x - y).abs()
        print("  Maximum absolute difference:", differences.max())

print("\n===== FINAL RESULT =====")

if all_identical:
    print("All duplicated feature pairs are identical.")
    print("One copy can safely be retained.")
else:
    print("Some feature pairs differ.")
    print("Investigate differences before removing columns.")

print("\nDuplicate feature check completed.")
