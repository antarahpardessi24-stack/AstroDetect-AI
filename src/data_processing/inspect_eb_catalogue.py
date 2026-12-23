
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_ROOT / "data" / "external"
    / "kepler_eb_catalogue.csv"
)

df = pd.read_csv(DATA_PATH)

print("\n===== ECLIPSING BINARY INSPECTION =====")

print("\nDataset Shape:", df.shape)

print("\nFirst 10 Records:")
print(df.head(10))

print("\nMissing Values:")
print(df.isnull().sum())

print("\nMorphology Statistics:")
print(df["morph"].describe())

print("\nMorphology Value Counts:")
print(df["morph"].value_counts().head(20))

print("\nUnique Stars:", df["KIC_EPIC"].nunique())

print("\nPeriod Statistics:")
print(df["period"].describe())
