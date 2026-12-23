
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

FILE_PATH = BASE_DIR / "data/processed/koi_label_audit.csv"

# Load the audit dataset
df = pd.read_csv(FILE_PATH)

print("\n===== LABEL AUDIT DATASET INSPECTION =====")

print("\nDataset shape:")
print(df.shape)

print("\nColumn names:")
print(df.columns.tolist())

print("\nFirst 10 records:")
print(df.head(10).to_string(index=False))

print("\nMissing values:")
print(df.isnull().sum().to_string())

print("\nUnique KOI signal identifiers:")
print(df["kepoi_name"].nunique())

print("\nUnique host stars:")
print(df["kepid"].nunique())

print("\nDuplicate KOI signal identifiers:")
print(df["kepoi_name"].duplicated().sum())
