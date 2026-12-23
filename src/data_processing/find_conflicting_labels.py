
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

KOI_FILE = (
    PROJECT_ROOT / "data" / "external"
    / "kepler_koi_catalogue.csv"
)

EB_FILE = (
    PROJECT_ROOT / "data" / "external"
    / "kepler_eb_catalogue.csv"
)

koi = pd.read_csv(KOI_FILE)
eb = pd.read_csv(EB_FILE)

# Group all KOI dispositions by star
star_labels = (
    koi.groupby("kepid")["koi_disposition"]
    .agg(lambda x: sorted(set(x)))
    .reset_index()
)

# Identify stars with multiple dispositions
conflicts = star_labels[
    star_labels["koi_disposition"].apply(len) > 1
]

# Identify confirmed and false-positive overlap stars
eb_ids = set(eb["KIC_EPIC"])

overlap = star_labels[
    star_labels["kepid"].isin(eb_ids)
]

print("\n===== LABEL CONFLICT ANALYSIS =====")

print("Stars with multiple KOI dispositions:", len(conflicts))

print("\nConflicting stars:")
print(conflicts.to_string(index=False))

print("\nOverlapping stars by disposition combination:")
print(
    overlap["koi_disposition"]
    .apply(lambda x: " + ".join(x))
    .value_counts()
)

# Save conflicts for further investigation
output = PROJECT_ROOT / "data" / "processed"
output.mkdir(parents=True, exist_ok=True)

conflicts.to_csv(
    output / "conflicting_koi_labels.csv",
    index=False
)

print("\nConflict report saved successfully!")
