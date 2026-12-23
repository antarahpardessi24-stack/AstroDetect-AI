import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data" / "raw" / "KIC_11904151_raw.csv"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

print("Original observations:", len(df))

# Keep observations with no quality flags
clean_df = df[df["quality"] == 0].copy()

OUTPUT_FILE = OUTPUT_DIR / "KIC_11904151_quality_filtered.csv"
clean_df.to_csv(OUTPUT_FILE, index=False)

print("Remaining observations:", len(clean_df))
print("Removed observations:", len(df) - len(clean_df))
print("Saved to:", OUTPUT_FILE)