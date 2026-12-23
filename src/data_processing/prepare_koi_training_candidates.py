
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_PATH = BASE_DIR / "data/processed/signal_level_dataset.csv"

OUTPUT_DIR = BASE_DIR / "data/processed"

# Load signal-level dataset
df = pd.read_csv(INPUT_PATH)

# Select records that do not need EB or conflict review
safe_records = df[
    (~df["is_eb"]) &
    (~df["has_conflicting_dispositions"])
].copy()

# Separate confirmed and false-positive signals
training_candidates = safe_records[
    safe_records["koi_disposition"].isin(
        ["CONFIRMED", "FALSE POSITIVE"]
    )
].copy()

# Keep candidate signals separately for future evaluation
candidate_holdout = safe_records[
    safe_records["koi_disposition"] == "CANDIDATE"
].copy()

# Save both datasets
training_path = OUTPUT_DIR / "koi_training_candidates.csv"
holdout_path = OUTPUT_DIR / "koi_candidate_holdout.csv"

training_candidates.to_csv(training_path, index=False)
candidate_holdout.to_csv(holdout_path, index=False)

# Display results
print("\n===== KOI TRAINING ELIGIBILITY =====")

print("Original signal records:", len(df))
print("Records after EB/conflict exclusion:", len(safe_records))

print("\nTraining candidate distribution:")
print(
    training_candidates["koi_disposition"]
    .value_counts()
    .to_string()
)

print("\nCandidate holdout records:", len(candidate_holdout))

print("\nUnique training host stars:",
      training_candidates["kepid"].nunique())

print("\nSaved training candidates:", training_path)
print("Saved candidate holdout:", holdout_path)
