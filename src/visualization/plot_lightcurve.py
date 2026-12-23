import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Dataset location
DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "KIC_11904151_raw.csv"
)

# Load data
df = pd.read_csv(DATA_PATH)

# Create figure
plt.figure(figsize=(14, 6))

# Plot light curve
plt.plot(
    df["time"],
    df["flux"],
    ".",
    markersize=1,
    alpha=0.6
)

# Labels and title
plt.title(
    "Kepler Light Curve - KIC 11904151",
    fontsize=15
)

plt.xlabel("Time (BJD - 2454833)")
plt.ylabel("Normalized Flux")

plt.grid(alpha=0.3)
plt.tight_layout()

# Save graph
OUTPUT_DIR = PROJECT_ROOT / "docs" / "plots"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

plt.savefig(
    OUTPUT_DIR / "kepler_lightcurve.png",
    dpi=300
)

plt.show()

print("Light curve visualization generated successfully!")