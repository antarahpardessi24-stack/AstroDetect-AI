
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

INPUT = ROOT / "data/processed/astrodetect_modeling_pilot.csv"
OUTPUT_CONSTANT = ROOT / "data/processed/constant_features.csv"
OUTPUT_DUPLICATES = ROOT / "data/processed/duplicate_features.csv"
OUTPUT_CORRELATION = ROOT / "data/processed/highly_correlated_features.csv"
OUTPUT_SUMMARY = ROOT / "data/processed/feature_reliability_summary.csv"

df = pd.read_csv(INPUT)

# Exclude identifiers and target from predictor audit
excluded = [
    "target_label",
    "kepid",
    "kepoi_name"
]

features = df.drop(columns=excluded, errors="ignore")

# Keep numeric features only
numeric = features.select_dtypes(include=[np.number])

# 1. Constant features
constant_features = [
    col for col in numeric.columns
    if numeric[col].nunique(dropna=False) <= 1
]

constant_report = pd.DataFrame({
    "feature": constant_features,
    "unique_values": [
        numeric[col].nunique(dropna=False)
        for col in constant_features
    ]
})

constant_report.to_csv(OUTPUT_CONSTANT, index=False)

# 2. Exact duplicate numeric columns
duplicate_pairs = []

columns = numeric.columns.tolist()

for i in range(len(columns)):
    for j in range(i + 1, len(columns)):
        col_a = columns[i]
        col_b = columns[j]

        if numeric[col_a].equals(numeric[col_b]):
            duplicate_pairs.append({
                "feature_1": col_a,
                "feature_2": col_b
            })

duplicate_report = pd.DataFrame(duplicate_pairs)
duplicate_report.to_csv(OUTPUT_DUPLICATES, index=False)

# 3. Highly correlated numeric features
corr = numeric.corr(method="spearman").abs()

correlated_pairs = []

for i in range(len(corr.columns)):
    for j in range(i + 1, len(corr.columns)):
        value = corr.iloc[i, j]

        if pd.notna(value) and value >= 0.95:
            correlated_pairs.append({
                "feature_1": corr.columns[i],
                "feature_2": corr.columns[j],
                "spearman_correlation": value
            })

correlation_report = pd.DataFrame(correlated_pairs)

if not correlation_report.empty:
    correlation_report = correlation_report.sort_values(
        "spearman_correlation",
        ascending=False
    )

correlation_report.to_csv(OUTPUT_CORRELATION, index=False)

# 4. Missingness
missing = numeric.isna().sum()

# 5. Feature summary
summary = pd.DataFrame({
    "feature": numeric.columns,
    "unique_values": [
        numeric[col].nunique(dropna=True)
        for col in numeric.columns
    ],
    "missing_values": [
        missing[col] for col in numeric.columns
    ],
    "mean": numeric.mean().values,
    "std": numeric.std().values
})

summary["constant_feature"] = (
    summary["feature"].isin(constant_features)
)

summary.to_csv(OUTPUT_SUMMARY, index=False)

# 6. Print results
print("\n===== FEATURE RELIABILITY AUDIT =====")

print("Dataset shape:", df.shape)
print("Numeric features:", numeric.shape[1])

print("\nConstant features:")
print(constant_report.to_string(index=False))

print("\nExact duplicate feature pairs:")
print("Total:", len(duplicate_report))
print(duplicate_report.head(30).to_string(index=False))

print("\nHighly correlated feature pairs (Spearman >= 0.95):")
print("Total:", len(correlation_report))
print(correlation_report.head(40).to_string(index=False))

print("\nFeatures with missing values:")
print(missing[missing > 0].to_string())

print("\nSaved reports:")
print(OUTPUT_CONSTANT)
print(OUTPUT_DUPLICATES)
print(OUTPUT_CORRELATION)
print(OUTPUT_SUMMARY)
