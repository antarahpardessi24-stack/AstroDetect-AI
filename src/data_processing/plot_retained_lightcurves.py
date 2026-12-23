
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DECISION_FILE = ROOT / "data/processed/pilot_coverage_decisions.csv"
LIGHTCURVE_DIR = ROOT / "data/raw/lightcurves"
OUTPUT_DIR = ROOT / "reports/figures/retained_lightcurves"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

decisions = pd.read_csv(DECISION_FILE)

retained = decisions[
    decisions["coverage_status"] == "RETAIN_FOR_PILOT_REVIEW"
]

for kepid in retained["kepid"]:

    file = LIGHTCURVE_DIR / f"KIC_{kepid}_long_cadence.csv"
    df = pd.read_csv(file)

    df["time"] = pd.to_numeric(df["time"], errors="coerce")
    df["flux"] = pd.to_numeric(df["flux"], errors="coerce")

    df = df.dropna(subset=["time", "flux"])
    df = df[df["flux"] > 0].sort_values("time")

    plt.figure(figsize=(12, 4))

    plt.scatter(
        df["time"],
        df["flux"],
        s=0.5,
        alpha=0.5
    )

    plt.title(f"Kepler Light Curve - KIC {kepid}")
    plt.xlabel("Time (BKJD)")
    plt.ylabel("Normalized Flux")
    plt.grid(alpha=0.2)
    plt.tight_layout()

    output = OUTPUT_DIR / f"KIC_{kepid}_lightcurve.png"
    plt.savefig(output, dpi=150)
    plt.close()

    print("Saved:", output)

print("\nGenerated diagnostic plots for", len(retained), "stars.")
