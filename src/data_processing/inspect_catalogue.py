
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_ROOT / "data" / "external"
    / "kepler_koi_catalogue.csv"
)

df = pd.read_csv(DATA_PATH)

print("\n===== KOI CATALOGUE INSPECTION =====")

print("\nDataset Shape:", df.shape)

print("\nFirst 5 Records:")
print(df.head())

print("\nColumn Names:")
print(df.columns.tolist())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nUnique Kepler Stars:", df["kepid"].nunique())

print("\nDisposition Counts:")
print(df["koi_disposition"].value_counts())
