
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

KOI_PATH = BASE_DIR / "data/external/kepler_koi_catalogue.csv"
EB_PATH = BASE_DIR / "data/external/kepler_eb_catalogue.csv"

OUTPUT_PATH = BASE_DIR / "data/processed/koi_label_audit.csv"

# Load catalogues
koi = pd.read_csv(KOI_PATH)
eb = pd.read_csv(EB_PATH)

# Standardise star identifiers
koi["kepid"] = pd.to_numeric(koi["kepid"], errors="coerce")
eb["KIC_EPIC"] = pd.to_numeric(eb["KIC_EPIC"], errors="coerce")

koi = koi.dropna(subset=["kepid"]).copy()
eb = eb.dropna(subset=["KIC_EPIC"]).copy()

koi["kepid"] = koi["kepid"].astype("int64")
eb["KIC_EPIC"] = eb["KIC_EPIC"].astype("int64")

# Identify EB stars
eb_ids = set(eb["KIC_EPIC"].unique())
koi["is_eb"] = koi["kepid"].isin(eb_ids)

# Find stars with multiple KOI dispositions
star_dispositions = (
    koi.groupby("kepid")["koi_disposition"]
    .apply(lambda values: set(values.dropna().str.upper()))
)

conflicting_ids = {
    kepid
    for kepid, dispositions in star_dispositions.items()
    if len(dispositions) > 1
}

koi["has_conflicting_dispositions"] = koi["kepid"].isin(
    conflicting_ids
)


# Assign audit status while preserving both review flags
def assign_audit_status(row):
    if row["is_eb"] and row["has_conflicting_dispositions"]:
        return "EB_AND_CONFLICT_REVIEW"

    if row["is_eb"]:
        return "EB_OVERLAP_REVIEW"

    if row["has_conflicting_dispositions"]:
        return "MULTI_DISPOSITION_REVIEW"

    disposition = str(row["koi_disposition"]).upper()

    if disposition == "CONFIRMED":
        return "CONFIRMED_EXOPLANET_SIGNAL"

    if disposition == "FALSE POSITIVE":
        return "FALSE_POSITIVE_SIGNAL"

    if disposition == "CANDIDATE":
        return "CANDIDATE_HOLDOUT"

    return "UNKNOWN_REVIEW"


koi["audit_status"] = koi.apply(assign_audit_status, axis=1)

# Save the audit dataset
koi.to_csv(OUTPUT_PATH, index=False)

print("\n===== IMPROVED KOI LABEL AUDIT =====")
print("Total KOI records:", len(koi))
print("Unique KOI stars:", koi["kepid"].nunique())

print("\nAudit status counts:")
print(koi["audit_status"].value_counts().to_string())

print("\nIndependent review flags:")
print("EB overlap records:", koi["is_eb"].sum())
print(
    "Multi-disposition records:",
    koi["has_conflicting_dispositions"].sum()
)
print(
    "Records requiring both reviews:",
    (
        koi["is_eb"] & koi["has_conflicting_dispositions"]
    ).sum()
)

print("\nSaved:", OUTPUT_PATH)
