
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

KOI_FILE = PROJECT_ROOT / "data" / "processed" / "koi_labelled_dataset.csv"
EB_FILE = PROJECT_ROOT / "data" / "external" / "kepler_eb_catalogue.csv"

koi = pd.read_csv(KOI_FILE)
eb = pd.read_csv(EB_FILE)

# Find overlapping KIC identifiers
overlap_ids = set(koi["kepid"]).intersection(
    set(eb["KIC_EPIC"])
)

overlap_koi = koi[koi["kepid"].isin(overlap_ids)]

print("\n===== OVERLAP DISPOSITION ANALYSIS =====")

print("Overlapping stars:", len(overlap_ids))

print("\nKOI record disposition counts:")
print(overlap_koi["koi_disposition"].value_counts())

print("\nUnique overlapping stars by disposition:")
print(
    overlap_koi.groupby("koi_disposition")["kepid"]
    .nunique()
)

print("\nSample overlapping records:")
print(
    overlap_koi[
        ["kepid", "kepoi_name", "koi_disposition"]
    ].head(20).to_string(index=False)
)
