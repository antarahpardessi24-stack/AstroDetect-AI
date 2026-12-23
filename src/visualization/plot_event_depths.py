
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
PLOT_DIR = PROJECT_ROOT / "docs" / "plots"

PLOT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = DATA_DIR / "individual_event_features.csv"

df = pd.read_csv(INPUT_FILE)

signals = df["kepoi_name"].unique()

fig, axes = plt.subplots(
    3, 2,
    figsize=(15, 13),
    constrained_layout=True
)

axes = axes.flatten()

for ax, signal_id in zip(axes, signals):

    signal_data = df.loc[
        df["kepoi_name"] == signal_id
    ]

    depths = signal_data["event_depth_ppm"]

    ax.boxplot(
        depths,
        patch_artist=True,
        showmeans=True
    )

    ax.scatter(
        [1] * len(depths),
        depths,
        alpha=0.55,
        s=22
    )

    ax.axhline(
        0,
        linestyle="--",
        linewidth=1,
        label="Zero depth"
    )

    ax.axhline(
        depths.median(),
        linestyle=":",
        linewidth=1.5,
        label="Median depth"
    )

    ax.set_title(
        f"{signal_id} | {len(depths)} events"
    )

    ax.set_ylabel("Event depth (ppm)")
    ax.set_xticks([])

    ax.legend(fontsize=8)

fig.suptitle(
    "AstroDetect AI - Individual Transit Depth Distribution",
    fontsize=15
)

output_path = (
    PLOT_DIR / "individual_event_depth_distributions.png"
)

plt.savefig(
    output_path,
    dpi=200,
    bbox_inches="tight"
)

plt.show()

print("\nEvent depth distribution plot saved:")
print(output_path)

print("\nEvent depth visualization completed!")
