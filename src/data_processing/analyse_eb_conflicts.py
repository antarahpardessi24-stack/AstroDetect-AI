
import pandas as pd
from pathlib import Path

# Define project file paths
BASE_DIR = Path(__file__).resolve().parents[2]

KOI_PATH = BASE_DIR / "data/external/kepler_koi_catalogue.csv"
EB_PATH = BASE_DIR / "data/external/kepler_eb_catalogue.csv"
OUTPUT_PATH = BASE_DIR / "data/processed/eb_koi_overlap_conflicts.csv"

# Load both catalogues
koi = pd.read_csv(KOI_PATH)
eb = pd.read_csv(EB_PATH)

# Standardise star IDs so both catalogues can be compared
koi["kepid"] = pd.to_numeric(koi["kepid"], errors="coerce")
eb["KIC_EPIC"] = pd.to_numeric(eb["KIC_EPIC"], errors="coerce")

# Keep valid star IDs
koi = koi.dropna(subset=["kepid"]).copy()
eb = eb.dropna(subset=["KIC_EPIC"]).copy()

koi["kepid"] = koi["kepid"].astype("int64")
eb["KIC_EPIC"] = eb["KIC_EPIC"].astype("int64")

# Get unique Eclipsing Binary star IDs
eb_ids = set(eb["KIC_EPIC"].unique())

# Keep KOI records belonging to Eclipsing Binary stars
overlap = koi[koi["kepid"].isin(eb_ids)].copy()

# Summarise all KOI dispositions for each overlapping star
summary = (
    overlap.groupby("kepid")
    .agg(
        dispositions=(
            "koi_disposition",
            lambda values: sorted(set(values.dropna().str.upper()))
        ),
        koi_record_count=("kepoi_name", "count"),
        koi_names=(
            "kepoi_name",
            lambda values: ", ".join(values.dropna().astype(str))
        )
    )
    .reset_index()
)

# Count distinct dispositions for each star
summary["disposition_count"] = summary["dispositions"].apply(len)

# Keep only stars with conflicting dispositions
conflicts = summary[summary["disposition_count"] > 1].copy()

# Convert disposition lists into readable text
conflicts["dispositions"] = conflicts["dispositions"].apply(
    lambda values: " + ".join(values)
)

# Save the report
conflicts.to_csv(OUTPUT_PATH, index=False)

print("\n===== EB AND KOI CONFLICT ANALYSIS =====")
print("Total overlapping stars:", len(summary))
print("Stars with multiple dispositions:", len(conflicts))

print("\nDisposition combinations:")
print(conflicts["dispositions"].value_counts().to_string())

print("\nFirst 10 conflicting stars:")
print(conflicts.head(10).to_string(index=False))

print("\nReport saved:", OUTPUT_PATH)
