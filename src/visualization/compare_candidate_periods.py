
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

policies = [
    "none",
    "quality_zero"
]

all_results = []

# ==========================================
# CREATE FIGURE
# ==========================================

fig, axes = plt.subplots(
    5,
    2,
    figsize=(16, 20),
    constrained_layout=True
)

print("\n===== COMPETING PERIOD VALIDATION =====")

# ==========================================
# PROCESS EACH STAR
# ==========================================

for row_index, kepid in enumerate(unstable_stars):

    print(f"\nProcessing KIC {kepid}")

    file_path = (
        INPUT_DIR /
        f"KIC_{kepid}_long_cadence.csv"
    )

    if not file_path.exists():
        print("Light curve file not found.")
        continue

    df = pd.read_csv(file_path)

    df["time"] = pd.to_numeric(
        df["time"], errors="coerce"
    )

    df["flux"] = pd.to_numeric(
        df["flux"], errors="coerce"
    )

    df["quality"] = pd.to_numeric(
        df["quality"], errors="coerce"
    )

    df = df.dropna(
        subset=["time", "flux", "quality"]
    )

    df = df[df["flux"] > 0]

    df = (
        df.sort_values("time")
        .drop_duplicates(subset="time")
    )

    # ======================================
    # COMPARE BOTH QUALITY POLICIES
    # ======================================

    for col_index, policy in enumerate(policies):

        ax = axes[row_index, col_index]

        candidate = bls_df[
            (bls_df["kepid"] == kepid)
            & (bls_df["quality_policy"] == policy)
            & (bls_df["peak_rank"] == 1)
        ]

        if candidate.empty:
            ax.set_title(
                f"KIC {kepid} - {policy}: No result"
            )
            continue

        candidate = candidate.iloc[0]

        period = float(candidate["period_days"])
        epoch = float(candidate["transit_time"])

        # ==================================
        # APPLY QUALITY POLICY
        # ==================================

        if policy == "quality_zero":

            selected = df[
                df["quality"] == 0
            ].copy()

        else:

            selected = df.copy()

        time = selected["time"].to_numpy()
        flux = selected["flux"].to_numpy()

        if len(flux) < 100:
            continue

        flux = flux / np.median(flux)

        # ==================================
        # CALCULATE PHASE
        # ==================================

        phase = (
            (time - epoch + period / 2)
            % period
        ) / period - 0.5

        # Sort by phase
        order = np.argsort(phase)

        phase = phase[order]
        flux = flux[order]

        # Zoom around transit
        zoom = (
            (phase >= -0.1)
            & (phase <= 0.1)
        )

        phase_zoom = phase[zoom]
        flux_zoom = flux[zoom]

        ax.scatter(
            phase_zoom,
            flux_zoom,
            s=3,
            alpha=0.2,
            label="Observations"
        )

        # ==================================
        # BINNED MEDIAN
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
            label="Binned median"
        )

        # ==================================
        # FORMAT PLOT
        # ==================================

        ax.set_title(
            f"KIC {kepid} | {policy}\n"
            f"Period: {period:.5f} days | "
            f"Duration: {candidate['duration_hours']:.1f} h"
        )

        ax.set_xlabel("Orbital Phase")
        ax.set_ylabel("Normalized Flux")

        ax.set_xlim(-0.1, 0.1)
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8)

        all_results.append({
            "kepid": kepid,
            "quality_policy": policy,
            "period_days": period,
            "duration_hours": candidate["duration_hours"],
            "depth_ppm": candidate["depth_ppm"],
            "bls_power": candidate["bls_power"],
            "observations": len(selected)
        })

        print(
            f"{policy}: Period={period:.5f} days | "
            f"Power={candidate['bls_power']:.5f}"
        )

# ==========================================
# SAVE FIGURE
# ==========================================

fig.suptitle(
    "AstroDetect AI: Competing BLS Period Validation",
    fontsize=16,
    fontweight="bold"
)

OUTPUT_FILE = (
    OUTPUT_DIR /
    "competing_bls_period_validation.png"
)

fig.savefig(
    OUTPUT_FILE,
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close(fig)

# ==========================================
# SAVE SUMMARY
# ==========================================

if all_results:

    summary = pd.DataFrame(all_results)

    summary.to_csv(
        DATA_DIR / "competing_period_validation_summary.csv",
        index=False
    )

print("\nSaved diagnostic figure:", OUTPUT_FILE)
print("\nCompeting period validation completed!")
