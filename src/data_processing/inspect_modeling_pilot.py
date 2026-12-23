
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

INPUT = ROOT / "data/processed/astrodetect_modeling_pilot.csv"

df = pd.read_csv(INPUT)

print("\n===== MODELING PILOT INSPECTION =====")

print("Shape:", df.shape)

print("\n===== COLUMN DETAILS =====")

for column in df.columns:
    print(
        f"{column:45} "
        f"{str(df[column].dtype):12} "
        f"unique={df[column].nunique()}"
    )

print("\n===== NUMERIC SUMMARY =====")
print(df.describe().T.to_string())

print("\n===== CONSTANT COLUMNS =====")

constant_columns = [
    col for col in df.columns
    if df[col].nunique(dropna=False) <= 1
]

print(constant_columns)

print("\n===== HIGH CORRELATION CHECK =====")

numeric = df.select_dtypes(include="number").drop(
    columns=["target_label"],
    errors="ignore"
)

corr = numeric.corr().abs()

for i in range(len(corr.columns)):
    for j in range(i + 1, len(corr.columns)):
        if corr.iloc[i, j] >= 0.95:
            print(
                corr.columns[i],
                "<->",
                corr.columns[j],
                ":",
                round(corr.iloc[i, j], 3)
            )

print("\nInspection completed.")
