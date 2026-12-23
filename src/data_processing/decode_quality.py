
import pandas as pd
import lightkurve as lk
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "processed" / "decoded_quality_flags.csv"
)

csv_files = sorted(INPUT_DIR.glob("KIC_*_long_cadence.csv"))

all_flags = []

print("\n===== DECODED QUALITY FLAGS: ALL 20 STARS =====")

for file_path in csv_files:

    kepid = int(file_path.stem.split("_")[1])
    df = pd.read_csv(file_path)

    quality = pd.to_numeric(df["quality"], errors="coerce")

    counts = quality.value_counts(dropna=True)

    for flag, count in counts.items():

        flag = int(flag)

        if flag == 0:
            continue

        description = lk.KeplerQualityFlags.decode(flag)

        all_flags.append({
            "kepid": kepid,
            "quality_flag": flag,
            "meaning": str(description),
            "occurrences": int(count)
        })

        print(f"\nKIC {kepid}")
        print("Flag:", flag)
        print("Meaning:", description)
        print("Occurrences:", count)

# Create combined report
summary = pd.DataFrame(all_flags)

if not summary.empty:
    combined = (
        summary.groupby(
            ["quality_flag", "meaning"],
            as_index=False
        )["occurrences"]
        .sum()
        .sort_values("occurrences", ascending=False)
    )

    print("\n===== MOST FREQUENT DECODED FLAGS =====")
    print(combined.head(20).to_string(index=False))

    summary.to_csv(OUTPUT_FILE, index=False)

    print("\nDecoded flag report saved:", OUTPUT_FILE)

print("\nStars analysed:", len(csv_files))
print("Non-zero flag entries:", len(summary))
print("\n===== DECODING COMPLETED =====")
