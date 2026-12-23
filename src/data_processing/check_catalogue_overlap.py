
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

KOI_FILE = (
    PROJECT_ROOT / "data" / "processed"
    / "koi_labelled_dataset.csv"
)

EB_FILE = (
    PROJECT_ROOT / "data" / "external"
    / "kepler_eb_catalogue.csv"
)

koi = pd.read_csv(KOI_FILE)
eb = pd.read_csv(EB_FILE)

# Convert identifiers to the same format
koi["kepid"] = pd.to_numeric(koi["kepid"])
eb["KIC_EPIC"] = pd.to_numeric(eb["KIC_EPIC"])

koi_ids = set(koi["kepid"].unique())
eb_ids = set(eb["KIC_EPIC"].unique())

overlap = koi_ids.intersection(eb_ids)

print("\n===== CATALOGUE OVERLAP ANALYSIS =====")

print("Unique KOI stars:", len(koi_ids))
print("Unique EB stars:", len(eb_ids))
print("Overlapping stars:", len(overlap))

print(
    "KOI-only stars:",
    len(koi_ids - eb_ids)
)

print(
    "EB-only stars:",
    len(eb_ids - koi_ids)
)

print("\nOverlapping KIC IDs:")
print(sorted(overlap)[:20])

