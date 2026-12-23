import pandas as pd
from pathlib import Path

# Locate project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Dataset path
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "KIC_11904151_raw.csv"

# Load dataset
df = pd.read_csv(DATA_PATH)

print("\n========== ASTRODETECT AI ==========")
print("DATASET INSPECTION")
print("===================================\n")

# Basic information
print("Dataset Shape:", df.shape)

print("\nFirst 5 Observations:")
print(df.head())

print("\nColumn Information:")
print(df.info())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nStatistical Summary:")
print(df.describe())

print("\n===================================")