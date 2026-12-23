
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

policies = ["none", "quality_zero"]

# ==========================================
# CREATE FIGURE
# ==========================================

fig, axes = plt.subplots(
    5,
    2,
    figsize=(16, 20),
    constrained_layout=True
)

print("\n===== FULL ORBITAL PHASE DIAGNOSTICS =====")

# ==========================================
# PROCESS EACH STAR
# ==========================================

for row_index, kepid in enumerate(unstable_stars):

    file_path = (
        INPUT_DIR /
        f"KIC_{kepid}_long_cadence.csv"
    )

    print(f"\nProcessing KIC {kepid}")

    if not file_path.exists():
        print("File not found.")
        continue

    df = pd.read_csv(file_path)

    for column in ["time", "flux", "quality"]:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    df = df.dropna(
        subset=["time", "flux", "quality"]
    )

    df = df[df["flux"] > 0]

    df = (
        df.sort_values("time")
        .drop_duplicates(subset="time")
    )

    for col_index, policy in enumerate(policies):

        ax = axes[row_index, col_index]

        candidate = bls_df[
            (bls_df["kepid"] == kepid)
            & (bls_df["quality_policy"] == policy)
            & (bls_df["peak_rank"] == 1)
        ]

        if candidate.empty:
            ax.set_title(f"KIC {kepid} - No result")
            continue

        candidate = candidate.iloc[0]

        period = float(candidate["period_days"])
        epoch = float(candidate["transit_time"])

        if policy == "quality_zero":
            selected = df[df["quality"] == 0].copy()
        else:
            selected = df.copy()

        time = selected["time"].to_numpy()
        flux = selected["flux"].to_numpy()

        if len(flux) < 100:
            continue

        normalized_flux = flux / np.median(flux)

        phase = (
            (time - epoch + period / 2) % period
        ) / period - 0.5

        order = np.argsort(phase)

        phase = phase[order]
        normalized_flux = normalized_flux[order]

        # Plot complete orbital phase
        ax.scatter(
            phase,
            normalized_flux,
            s=2,
            alpha=0.2
        )

        # Median bins
        bin_edges = np.linspace(-0.5, 0.5, 201)

        bin_centers = (
            bin_edges[:-1] + bin_edges[1:]
        ) / 2

        bin_indices = np.digitize(
            phase, bin_edges
        )

        binned_flux = []

        for i in range(1, len(bin_edges)):
            values = normalized_flux[
                bin_indices == i
            ]

            if len(values) >= 3:
                binned_flux.append(np.median(values))
            else:
                binned_flux.append(np.nan)

        ax.plot(
            bin_centers,
            binned_flux,
            linewidth=1.3
        )

        ax.set_title(
            f"KIC {kepid} | {policy}\n"
            f"Period: {period:.4f} days"
        )

        ax.set_xlabel("Orbital Phase")
        ax.set_ylabel("Normalized Flux")

        ax.set_xlim(-0.5, 0.5)
        ax.grid(alpha=0.25)

        print(
            f"{policy}: Period={period:.4f} days, "
            f"Observations={len(selected)}"
        )

# ==========================================
# SAVE FIGURE
# ==========================================

fig.suptitle(
    "AstroDetect AI: Full Orbital Phase Diagnostics",
    fontsize=16,
    fontweight="bold"
)

output_file = (
    OUTPUT_DIR / "full_orbital_phase_diagnostics.png"
)

fig.savefig(
    output_file,
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close(fig)

print("\nSaved:", output_file)
print("\nFull phase diagnostics completed!")
