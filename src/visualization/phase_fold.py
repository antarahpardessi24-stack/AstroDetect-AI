
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path

# ==========================================
# PROJECT DIRECTORIES
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"
DATA_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "docs" / "plots"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# LOAD BLS PEAK RESULTS
# ==========================================

BLS_FILE = (
    DATA_DIR / "unstable_bls_peak_analysis.csv"
)

bls_df = pd.read_csv(BLS_FILE)

unstable_stars = [
    12058204,
    5026023,
    5872139,
    9328864,
    9396760
]

print("\n===== TRANSIT REGION INSPECTION =====")

# ==========================================
# CREATE FIGURE
# ==========================================

fig, axes = plt.subplots(
    3,
    2,
    figsize=(17, 16),
    constrained_layout=True
)

axes = axes.flatten()

# ==========================================
# PROCESS EACH STAR
# ==========================================

for ax, kepid in zip(axes, unstable_stars):

    print(f"\nProcessing KIC {kepid}...")

    file_path = (
        INPUT_DIR /
        f"KIC_{kepid}_long_cadence.csv"
    )

    if not file_path.exists():

        print("Light curve file not found.")
        ax.set_title(f"KIC {kepid} - File unavailable")
        continue

    df = pd.read_csv(file_path)

    time = pd.to_numeric(
        df["time"], errors="coerce"
    ).to_numpy()

    flux = pd.to_numeric(
        df["flux"], errors="coerce"
    ).to_numpy()

    quality = pd.to_numeric(
        df["quality"], errors="coerce"
    ).to_numpy()

    valid = (
        np.isfinite(time)
        & np.isfinite(flux)
        & np.isfinite(quality)
        & (flux > 0)
    )

    time = time[valid]
    flux = flux[valid]
    quality = quality[valid].astype(np.int64)

    order = np.argsort(time)

    time = time[order]
    flux = flux[order]
    quality = quality[order]

    # ======================================
    # GET TOP BLS PEAK FOR EACH POLICY
    # ======================================

    star_results = bls_df[
        bls_df["kepid"] == kepid
    ]

    if star_results.empty:

        ax.set_title(f"KIC {kepid} - No BLS result")
        continue

    # Use the strongest peak under the unfiltered policy
    none_result = star_results[
        star_results["quality_policy"] == "none"
    ].sort_values("peak_rank")

    if none_result.empty:

        ax.set_title(f"KIC {kepid} - No unfiltered peak")
        continue

    period = float(
        none_result.iloc[0]["period_days"]
    )

    transit_time = float(
        none_result.iloc[0]["transit_time"]
    )

    print(
        f"Selected common period: {period:.5f} days"
    )

    # ======================================
    # COMPARE QUALITY POLICIES
    # ======================================

    policies = [
        ("none", "gray"),
        ("quality_zero", "blue")
    ]

    for policy, color in policies:

        if policy == "none":

            mask = np.ones(
                len(quality),
                dtype=bool
            )

        else:

            mask = quality == 0

        selected_time = time[mask]
        selected_flux = flux[mask]

        if len(selected_flux) < 10:
            continue

        normalized_flux = (
            selected_flux / np.median(selected_flux)
        )

        phase = (
            (
                selected_time
                - transit_time
                + period / 2
            ) % period
        ) / period - 0.5

        # Zoom into transit region
        zoom = (
            (phase >= -0.1)
            & (phase <= 0.1)
        )

        phase_zoom = phase[zoom]
        flux_zoom = normalized_flux[zoom]

        ax.scatter(
            phase_zoom,
            flux_zoom,
            s=3,
            alpha=0.15,
            color=color,
            label=f"{policy} observations"
        )

        # ==================================
        # BIN OBSERVATIONS
        # ==================================

        bin_edges = np.linspace(
            -0.1,
            0.1,
            81
        )

        bin_centers = (
            bin_edges[:-1] + bin_edges[1:]
        ) / 2

        bin_indices = np.digitize(
            phase_zoom,
            bin_edges
        )

        binned_flux = []

        for i in range(1, len(bin_edges)):

            values = flux_zoom[
                bin_indices == i
            ]

            if len(values) >= 3:

                binned_flux.append(
                    np.median(values)
                )

            else:

                binned_flux.append(np.nan)

        ax.plot(
            bin_centers,
            binned_flux,
            linewidth=1.5,
            color=color,
            label=f"{policy} binned"
        )

    # ======================================
    # FORMAT PANEL
    # ======================================

    ax.set_title(
        f"KIC {kepid} | Period: {period:.3f} days",
        fontsize=11,
        fontweight="bold"
    )

    ax.set_xlabel("Orbital Phase")
    ax.set_ylabel("Normalized Flux")

    ax.set_xlim(-0.1, 0.1)

    ax.grid(alpha=0.25)

    ax.legend(fontsize=7)

# ==========================================
# HIDE UNUSED PANEL
# ==========================================

axes[-1].axis("off")

# ==========================================
# SAVE FIGURE
# ==========================================

fig.suptitle(
    "AstroDetect AI: Unstable BLS Candidate "
    "Transit Region Comparison",
    fontsize=16,
    fontweight="bold"
)

output_file = (
    OUTPUT_DIR /
    "unstable_stars_transit_region_comparison.png"
)

fig.savefig(
    output_file,
    dpi=300,
    bbox_inches="tight"
)

print("\nSaved diagnostic figure:")
print(output_file)

plt.show()
plt.close(fig)

print("\nTransit region inspection completed!")
