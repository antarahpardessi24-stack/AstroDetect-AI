import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed"
    / "KIC_11904151_quality_filtered.csv"
)

df = pd.read_csv(DATA_PATH)

plt.figure(figsize=(14, 6))

plt.plot(
    df["time"],
    df["flux"],
    ".",
    markersize=1,
    alpha=0.6
)

plt.title("Quality-Filtered Kepler Light Curve - KIC 11904151")
plt.xlabel("Time (BJD - 2454833)")
plt.ylabel("Normalized Flux")
plt.grid(alpha=0.3)

plt.tight_layout()

OUTPUT_DIR = PROJECT_ROOT / "docs" / "plots"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

plt.savefig(
    OUTPUT_DIR / "filtered_lightcurve.png",
    dpi=300
)

plt.show()

print("Filtered light curve generated successfully!")