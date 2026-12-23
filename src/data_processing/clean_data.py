
import pandas as pd
import numpy as np
from pathlib import Path

# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Input and output paths
RAW_DATA = PROJECT_ROOT / "data" / "raw" / "KIC_11904151_raw.csv"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
df = pd.read_csv(RAW_DATA)

print("\n===== ASTRODETECT AI DATA CLEANING =====")
print("Original observations:", len(df))

# Step 1: Remove duplicate rows
df = df.drop_duplicates()

# Step 2: Remove missing values
df = df.dropna(subset=["time", "flux", "flux_err", "quality"])

# Step 3: Remove invalid numerical values
df = df.replace([np.inf, -np.inf], np.nan)
df = df.dropna(subset=["time", "flux", "flux_err"])

# Step 4: Remove invalid measurements
df = df[df["flux_err"] > 0]

# Step 5: Sort observations by time
df = df.sort_values("time").reset_index(drop=True)

# Step 6: Save cleaned dataset
OUTPUT_FILE = OUTPUT_DIR / "KIC_11904151_clean.csv"
df.to_csv(OUTPUT_FILE, index=False)

print("\n===== CLEANING SUMMARY =====")
print("Remaining observations:", len(df))
print("Removed observations:", 51973 - len(df))
print("Missing values:", df.isnull().sum().sum())
print("Saved file:", OUTPUT_FILE)

print("\nData cleaning completed successfully!")
