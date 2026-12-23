import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import lightkurve as lk

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"
OUTPUT_DIR = PROJECT_ROOT / "docs" / "plots"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

unstable_stars = [
    11192998,
    12058204,
    5026023,
    5872139,
    9396760,
    10252275
]

print("\n===== SIX-STAR QUALITY DIAGNOSTICS =====")

fig, axes = plt.subplots(3, 2, figsize=(16, 13))
axes = axes.flatten()

for ax, kepid in zip(axes, unstable_stars):

    file = INPUT_DIR / f"KIC_{kepid}_long_cadence.csv"

    if not file.exists():
        print(f"Missing file for KIC {kepid}")
        ax.set_title(f"KIC {kepid} - File missing")
        continue

    df = pd.read_csv(file)

    time = pd.to_numeric(df["time"], errors="coerce").to_numpy()
    flux = pd.to_numeric(df["flux"], errors="coerce").to_numpy()
    quality = pd.to_numeric(df["quality"], errors="coerce").to_numpy()

    valid = (
        np.isfinite(time)
        & np.isfinite(flux)
        & np.isfinite(quality)
    )

    time = time[valid]
    flux = flux[valid]
    quality = quality[valid].astype(np.int64)

    order = np.argsort(time)
    time = time[order]
    flux = flux[order]
    quality = quality[order]

    normalized_flux = flux / np.median(flux)

    for policy, color in [
        ("none", "gray"),
        ("hard", "blue")
    ]:

        mask = lk.KeplerQualityFlags.create_quality_mask(
            quality,
            bitmask=policy
        )

        ax.plot(
            time[mask],
            normalized_flux[mask],
            ".",
            markersize=1,
            alpha=0.5,
            color=color,
            label=policy
        )

    ax.set_title(f"KIC {kepid}")
    ax.set_xlabel("Time (BJD - 2454833)")
    ax.set_ylabel("Normalized Flux")
    ax.grid(alpha=0.2)
    ax.legend(markerscale=4)

plt.suptitle(
    "AstroDetect AI: Six-Star Quality Diagnostics",
    fontsize=16
)

plt.tight_layout()

output_file = OUTPUT_DIR / "six_star_quality_diagnostics.png"

plt.savefig(output_file, dpi=300)
plt.show()

print("\nDiagnostic plot saved successfully:")
print(output_file)
