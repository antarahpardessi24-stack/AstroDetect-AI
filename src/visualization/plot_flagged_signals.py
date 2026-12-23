
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
LIGHTCURVE_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"
PLOT_DIR = PROJECT_ROOT / "docs" / "plots"

PLOT_DIR.mkdir(parents=True, exist_ok=True)

# Load catalogue
signals = pd.read_csv(
    DATA_DIR / "astrodetect_pilot_signal_dataset.csv"
)

# Six signals requiring investigation
flagged_ids = [
    "K01908.01",
    "K01908.02",
    "K04988.01",
    "K05595.01",
    "K08110.01",
    "K08203.01"
]

# Create figure
fig, axes = plt.subplots(
    3,
    2,
    figsize=(15, 14),
    constrained_layout=True
)

axes = axes.flatten()

for ax, signal_id in zip(axes, flagged_ids):

    row = signals.loc[
        signals["kepoi_name"] == signal_id
    ].iloc[0]

    kepid = int(row["kepid"])

    period = row["koi_period"]
    epoch = row["koi_time0bk"]
    duration_hours = row["koi_duration"]

    # Load light curve
    file_path = (
        LIGHTCURVE_DIR /
        f"KIC_{kepid}_long_cadence.csv"
    )

    lc = pd.read_csv(file_path)

    time = pd.to_numeric(
        lc["time"],
        errors="coerce"
    ).to_numpy()

    flux = pd.to_numeric(
        lc["flux"],
        errors="coerce"
    ).to_numpy()

    # Remove invalid observations
    valid = (
        np.isfinite(time)
        & np.isfinite(flux)
        & (flux > 0)
    )

    time = time[valid]
    flux = flux[valid]

    # Calculate orbital phase
    phase = (
        (time - epoch + period / 2) % period
    ) - period / 2

    # Convert phase into hours
    phase_hours = phase * 24

    # Normalize flux
    normalized_flux = (
        flux / np.median(flux)
    )

    # Keep observations within +/- 12 hours
    visible = (
        (phase_hours >= -12)
        & (phase_hours <= 12)
    )

    phase_hours = phase_hours[visible]
    normalized_flux = normalized_flux[visible]

    # Plot original observations
    ax.scatter(
        phase_hours,
        normalized_flux,
        s=2,
        alpha=0.12,
        label="Observations"
    )

    # Create 0.5-hour bins
    bin_width = 0.5

    bins = np.arange(
        -12,
        12 + bin_width,
        bin_width
    )

    bin_indices = np.digitize(
        phase_hours,
        bins
    )

    binned_phase = []
    binned_flux = []

    for i in range(1, len(bins)):

        mask = bin_indices == i

        if mask.sum() >= 3:

            binned_phase.append(
                np.median(phase_hours[mask])
            )

            binned_flux.append(
                np.median(normalized_flux[mask])
            )

    # Plot binned median flux
    ax.plot(
        binned_phase,
        binned_flux,
        marker="o",
        markersize=3,
        linewidth=1.2,
        label="0.5-hour bin median"
    )

    # Mark expected transit duration
    half_duration = duration_hours / 2

    ax.axvspan(
        -half_duration,
        half_duration,
        alpha=0.15,
        label="Expected transit window"
    )

    # Reference flux
    ax.axhline(
        1,
        linestyle="--",
        linewidth=1
    )

    ax.set_title(
        f"{signal_id} | KIC {kepid}"
    )

    ax.set_xlabel(
        "Time from transit centre (hours)"
    )

    ax.set_ylabel(
        "Normalized flux"
    )

    ax.set_xlim(-12, 12)

    ax.legend(fontsize=7)

# Main title
fig.suptitle(
    "AstroDetect AI - Phase-Binned Signal Diagnostics",
    fontsize=15
)

# Save plot
output_path = (
    PLOT_DIR /
    "flagged_signal_binned_diagnostics.png"
)

plt.savefig(
    output_path,
    dpi=200,
    bbox_inches="tight"
)

plt.show()

print("\nPhase-binned diagnostic plot saved successfully!")

print(output_path)
