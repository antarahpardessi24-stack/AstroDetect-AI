
import io

import numpy as np
import pandas as pd


# Configuration
REQUIRED_COLUMNS = ["time", "flux"]
MAX_PREVIEW_POINTS = 1000


def process_lightcurve(file_bytes: bytes) -> dict:
    """
    Preprocess a Kepler/TESS light-curve CSV file.

    Operations:
    1. Read CSV data.
    2. Normalize column names.
    3. Validate required columns.
    4. Convert time and flux to numeric values.
    5. Remove missing and infinite values.
    6. Sort observations by time.
    7. Calculate preprocessing statistics.
    8. Generate preview points for visualization.
    """

    # 1. Read CSV file
    try:
        df = pd.read_csv(io.BytesIO(file_bytes))
    except Exception as exc:
        raise ValueError(f"Could not read CSV file: {exc}")

    if df.empty:
        raise ValueError("The uploaded CSV file is empty.")

    # 2. Normalize column names
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
    )

    # 3. Validate required columns
    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing_columns)
            + ". The CSV must contain time and flux columns."
        )

    total_rows = len(df)

    # 4. Keep required columns and convert to numeric
    clean_df = df[["time", "flux"]].copy()

    clean_df["time"] = pd.to_numeric(
        clean_df["time"], errors="coerce"
    )

    clean_df["flux"] = pd.to_numeric(
        clean_df["flux"], errors="coerce"
    )

    # 5. Remove missing and infinite values
    clean_df = clean_df.replace(
        [np.inf, -np.inf], np.nan
    )

    clean_df = clean_df.dropna(
        subset=["time", "flux"]
    )

    valid_rows = len(clean_df)
    removed_rows = total_rows - valid_rows

    if valid_rows < 2:
        raise ValueError(
            "Not enough valid observations after preprocessing. "
            "At least 2 valid rows are required."
        )

    # 6. Sort observations by time
    clean_df = clean_df.sort_values(
        by="time"
    ).reset_index(drop=True)

    # 7. Calculate statistics
    time_values = clean_df["time"].to_numpy(
        dtype=float
    )

    flux_values = clean_df["flux"].to_numpy(
        dtype=float
    )

    time_baseline = float(
        time_values.max() - time_values.min()
    )

    flux_mean = float(np.mean(flux_values))
    flux_median = float(np.median(flux_values))
    flux_std = float(np.std(flux_values))
    flux_min = float(np.min(flux_values))
    flux_max = float(np.max(flux_values))

    retention_percentage = (
        valid_rows / total_rows
    ) * 100

    # 8. Generate preview points
    sample_size = min(
        MAX_PREVIEW_POINTS,
        valid_rows
    )

    indices = np.linspace(
        0,
        valid_rows - 1,
        sample_size,
        dtype=int
    )

    preview_points = [
        {
            "time": float(time_values[i]),
            "flux": float(flux_values[i])
        }
        for i in indices
    ]

    # 9. Return preprocessing results
    return {
        "status": "success",
        "total_rows": int(total_rows),
        "valid_rows": int(valid_rows),
        "removed_rows": int(removed_rows),
        "retention_percentage": round(
            float(retention_percentage), 2
        ),
        "time_baseline_days": round(
            time_baseline, 4
        ),
        "flux_mean": flux_mean,
        "flux_median": flux_median,
        "flux_std": flux_std,
        "flux_min": flux_min,
        "flux_max": flux_max,
        "preview_points": preview_points,
        "message": "Light curve preprocessing completed successfully."
    }
