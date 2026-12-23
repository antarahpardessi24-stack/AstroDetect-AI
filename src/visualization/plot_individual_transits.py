
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
LIGHTCURVE_DIR = PROJECT_ROOT / "data" / "raw" / "lightcurves"
PLOT_DIR = PROJECT_ROOT / "docs" / "plots"

PLOT_DIR.mkdir(parents=True, exist_ok=True)

signals = pd.read_csv(
    DATA_DIR / "astrodetect_pilot_signal_dataset.csv"
)

flagged_ids = [
    "K01908.01",
    "K01908.02",
    "K04988.01",
    "K05595.01",
    "K08110.01",
    "K08203.01"
]

fig, axes = plt.subplots(
    3, 2,
    figsize=(15, 14),
    constrained_layout=True
)

axes = axes.flatten()

for ax, signal_id in zip(axes, flagged_ids):

    row = signals.loc[
        signals["kepoi_name"] == signal_id
    ].iloc[0]

    kepid = int(row["kepid"])
    period = float(row["koi_period"])
    epoch = float(row["koi_time0bk"])
    duration_hours = float(row["koi_duration"])

    duration_days = duration_hours / 24

    file_path = (
        LIGHTCURVE_DIR /
        f"KIC_{kepid}_long_cadence.csv"
    )

    lc = pd.read_csv(file_path)

    time = pd.to_numeric(
        lc["time"], errors="coerce"
    ).to_numpy()

    flux = pd.to_numeric(
        lc["flux"], errors="coerce"
    ).to_numpy()

    valid = (
        np.isfinite(time)
        & np.isfinite(flux)
        & (flux > 0)
    )

    time = time[valid]
    flux = flux[valid]

    order = np.argsort(time)
    time = time[order]
    flux = flux[order]

    # Find predicted transit centres within the data range
    first_n = int(np.ceil((time.min() - epoch) / period))
    last_n = int(np.floor((time.max() - epoch) / period))

    centers = (
        epoch + np.arange(first_n, last_n + 1) * period
    )

    # Extract events with enough local baseline observations
    usable_events = []

    for center in centers:

        relative_hours = (time - center) * 24

        event_mask = (
            np.abs(relative_hours) <= 2 * duration_hours
        )

        baseline_mask = (
            (np.abs(relative_hours) >= 1.5 * duration_hours)
            & (np.abs(relative_hours) <= 4 * duration_hours)
        )

        event_time = relative_hours[event_mask]
        event_flux = flux[event_mask]
        baseline_flux = flux[baseline_mask]

        in_transit_count = np.sum(
            np.abs(event_time) <= duration_hours / 2
        )

        if (
            in_transit_count >= 1
            and len(baseline_flux) >= 3
        ):
            usable_events.append({
                "center": center,
                "time": event_time,
                "flux": event_flux,
                "baseline": np.median(baseline_flux)
            })

    # Select up to six events distributed across the timeline
    if len(usable_events) > 6:

        selected_indices = np.linspace(
            0,
            len(usable_events) - 1,
            6,
            dtype=int
        )

        selected_events = [
            usable_events[i] for i in selected_indices
        ]

    else:
        selected_events = usable_events

    # Plot selected individual events
    for index, event in enumerate(selected_events):

        normalized_flux = (
            event["flux"] / event["baseline"]
        )

        ax.scatter(
            event["time"],
            normalized_flux,
            s=9,
            alpha=0.65,
            label=f"Event {index + 1}"
        )

    # Expected transit duration
    ax.axvspan(
        -duration_hours / 2,
        duration_hours / 2,
        alpha=0.12,
        label="Expected transit"
    )

    ax.axhline(
        1,
        linestyle="--",
        linewidth=1
    )

    ax.set_title(
        f"{signal_id} | KIC {kepid}\n"
        f"Usable events: {len(usable_events)}"
    )

    ax.set_xlabel("Time from transit centre (hours)")
    ax.set_ylabel("Locally normalized flux")

    ax.set_xlim(
        -2 * duration_hours,
        2 * duration_hours
    )

    ax.legend(fontsize=7)

fig.suptitle(
    "AstroDetect AI - Individual Transit Event Comparison",
    fontsize=15
)

output_path = (
    PLOT_DIR / "individual_transit_event_diagnostics.png"
)

plt.savefig(
    output_path,
    dpi=200,
    bbox_inches="tight"
)

plt.show()

print("\n===== INDIVIDUAL TRANSIT ANALYSIS =====")

print("Signals analysed:", len(flagged_ids))
print("Plot saved to:", output_path)

print("\nIndividual transit event analysis completed!")
