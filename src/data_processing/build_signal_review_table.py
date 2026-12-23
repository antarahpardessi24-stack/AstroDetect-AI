
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"

INPUT = PROCESSED / "astrodetect_final_pilot_dataset.csv"
EVENT_FILE = PROCESSED / "all_signal_event_quality_report.csv"
COVERAGE_FILE = PROCESSED / "transit_coverage_summary.csv"
BLS_FILE = PROCESSED / "bls_validation_report.csv"
STAR_FILE = PROCESSED / "star_coverage_summary.csv"

OUTPUT = PROCESSED / "astrodetect_signal_review.csv"


def load_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return pd.read_csv(path)


def main():

    # Load primary signal dataset
    df = load_csv(INPUT)

    df["kepid"] = pd.to_numeric(
        df["kepid"], errors="raise"
    ).astype(int)

    # Remove overlapping columns from primary dataset
    # so the audit sources remain authoritative.
    event = load_csv(EVENT_FILE)

    event_cols = [
        "kepoi_name",
        "usable_events_3plus_points",
        "usable_event_fraction",
        "median_depth_ppm",
        "depth_variability_ratio",
        "positive_event_fraction",
        "negative_event_fraction",
        "review_status"
    ]

    event = event[event_cols].rename(columns={
        "review_status": "event_review_status"
    })

    event_fields = [c for c in event.columns if c != "kepoi_name"]
    df = df.drop(columns=event_fields, errors="ignore")

    df = df.merge(
        event,
        on="kepoi_name",
        how="left",
        validate="one_to_one"
    )

    # Transit coverage
    coverage = load_csv(COVERAGE_FILE)

    coverage_cols = [
        "kepoi_name",
        "predicted_events_in_range",
        "events_with_observations",
        "events_with_3plus_points",
        "event_coverage_fraction"
    ]

    coverage = coverage[coverage_cols]

    df = df.drop(
        columns=[
            c for c in coverage_cols
            if c != "kepoi_name" and c in df.columns
        ],
        errors="ignore"
    )

    df = df.merge(
        coverage,
        on="kepoi_name",
        how="left",
        validate="one_to_one"
    )

    # BLS validation
    bls = load_csv(BLS_FILE)

    bls_cols = [
        "kepid",
        "validation_status",
        "validation_reason",
        "period_stability",
        "duration_warning",
        "duration_boundary_either",
        "period_difference_percent"
    ]

    bls = bls[bls_cols].copy()
    bls["kepid"] = pd.to_numeric(
        bls["kepid"], errors="raise"
    ).astype(int)

    bls_fields = [c for c in bls.columns if c != "kepid"]
    df = df.drop(columns=bls_fields, errors="ignore")

    df = df.merge(
        bls,
        on="kepid",
        how="left",
        validate="many_to_one"
    )

    # Star coverage
    stars = load_csv(STAR_FILE)

    star_cols = [
        "kepid",
        "largest_gap_days",
        "very_large_gaps",
        "available_quarters",
        "checked_quarters"
    ]

    stars = stars[star_cols].copy()
    stars["kepid"] = pd.to_numeric(
        stars["kepid"], errors="raise"
    ).astype(int)

    star_fields = [c for c in stars.columns if c != "kepid"]
    df = df.drop(columns=star_fields, errors="ignore")

    df = df.merge(
        stars,
        on="kepid",
        how="left",
        validate="many_to_one"
    )

    # Quality flags
    df["low_transit_coverage"] = (
        df["event_coverage_fraction"].lt(0.80)
    )

    df["low_event_sampling"] = (
        df["usable_event_fraction"].lt(0.80)
    )

    df["unstable_period"] = (
        df["period_stability"]
        .astype(str)
        .str.contains("unstable", case=False, na=False)
    )

    df["duration_boundary_flag"] = (
        df["duration_boundary_either"]
        .fillna(False)
        .astype(bool)
    )

    df["large_observation_gap"] = (
        df["largest_gap_days"].gt(30)
    )

    df["event_quality_review"] = (
        df["event_review_status"]
        .astype(str)
        .str.contains("review", case=False, na=False)
    )

    def assign_review(row):
        reasons = []

        if row["low_transit_coverage"]:
            reasons.append("Low transit coverage")

        if row["low_event_sampling"]:
            reasons.append("Low event sampling")

        if row["unstable_period"]:
            reasons.append("Unstable BLS period")

        if row["duration_boundary_flag"]:
            reasons.append("BLS duration boundary")

        if row["large_observation_gap"]:
            reasons.append("Large observation gap")

        if row["event_quality_review"]:
            reasons.append("Event quality review")

        if reasons:
            return pd.Series([
                "REQUIRES_REVIEW",
                "; ".join(reasons)
            ])

        return pd.Series([
            "REVIEW_CANDIDATE",
            "No automatic review flags"
        ])

    df[["signal_review_category", "review_reasons"]] = (
        df.apply(assign_review, axis=1)
    )

    # Save
    df.to_csv(OUTPUT, index=False)

    print("\n===== ASTRODETECT SIGNAL REVIEW =====")
    print("Total signals:", len(df))
    print("Unique stars:", df["kepid"].nunique())

    print("\nReview categories:")
    print(df["signal_review_category"].value_counts())

    print("\nMissing values:")
    print(df[
        [
            "event_review_status",
            "event_coverage_fraction",
            "period_stability",
            "largest_gap_days"
        ]
    ].isna().sum())

    print("\nSignals requiring review:")
    print(
        df.loc[
            df["signal_review_category"] == "REQUIRES_REVIEW",
            ["kepoi_name", "kepid", "review_reasons"]
        ].to_string(index=False)
    )

    print("\nSaved:", OUTPUT)


if __name__ == "__main__":
    main()
