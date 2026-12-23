
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import lightkurve as lk

from pathlib import Path

# ==========================================
# PROJECT DIRECTORIES
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"
OUTPUT_DIR = PROJECT_ROOT / "docs" / "plots"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# STARS WITH CHANGED BLS PERIODS
# ==========================================

unstable_stars = [
    11192998,
    12058204,
    5026023,
    5872139,
    9396760,
    10252275
]

print("\n===== SIX-STAR QUALITY DIAGNOSTICS =====")

# ==========================================
# CREATE SIX-PANEL FIGURE
# ==========================================

fig, axes = plt.subplots(
    3,
    2,
    figsize=(18, 15),
    constrained_layout=True
)

axes = axes.flatten()

# ==========================================
# PROCESS EACH STAR
# ==========================================

for ax, kepid in zip(axes, unstable_stars):

    file = INPUT_DIR / f"KIC_{kepid}_long_cadence.csv"

    print(f"\nProcessing KIC {kepid}...")

    if not file.exists():
        print(f"File not found: {file}")
        ax.set_title(f"KIC {kepid} - File missing")
        continue

    df = pd.read_csv(file)

    time = pd.to_numeric(
        df["time"], errors="coerce"
    ).to_numpy()

    flux = pd.to_numeric(
        df["flux"], errors="coerce"
    ).to_numpy()

    quality = pd.to_numeric(
        df["quality"], errors="coerce"
    ).to_numpy(dtype=float)

    # Remove invalid observations
    valid = (
        np.isfinite(time)
        & np.isfinite(flux)
        & np.isfinite(quality)
    )

    time = time[valid]
    flux = flux[valid]
    quality = quality[valid].astype(np.int64)

    # Sort by observation time
    order = np.argsort(time)

    time = time[order]
    flux = flux[order]
    quality = quality[order]

    # Normalize flux
    median_flux = np.median(flux)

    if median_flux <= 0:
        print("Invalid median flux. Skipping.")
        ax.set_title(f"KIC {kepid} - Invalid flux")
        continue

    normalized_flux = flux / median_flux

    # ======================================
    # COMPARE QUALITY POLICIES
    # ======================================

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
            markersize=1.2,
            alpha=0.45,
            color=color,
            label=policy
        )

    # ======================================
    # FORMAT EACH PANEL
    # ======================================

    ax.set_title(
        f"KIC {kepid}",
        fontsize=12,
        fontweight="bold",
        pad=10
    )

    ax.set_xlabel(
        "Time (BJD - 2454833)",
        fontsize=9
    )

    ax.set_ylabel(
        "Normalized Flux",
        fontsize=9
    )

    ax.tick_params(
        axis="both",
        labelsize=8
    )

    ax.grid(
        alpha=0.2
    )

    ax.legend(
        fontsize=9,
        markerscale=4,
        loc="upper right"
    )

# ==========================================
# MAIN TITLE AND SAVE
# ==========================================

fig.suptitle(
    "AstroDetect AI: Six-Star Quality Diagnostics",
    fontsize=17,
    fontweight="bold"
)

output_file = (
    OUTPUT_DIR / "six_star_quality_diagnostics.png"
)

fig.savefig(
    output_file,
    dpi=300,
    bbox_inches="tight"
)

print("\nDiagnostic plot saved successfully:")
print(output_file)

plt.show()
plt.close(fig)

print("\nSix-star diagnostic analysis completed!")
