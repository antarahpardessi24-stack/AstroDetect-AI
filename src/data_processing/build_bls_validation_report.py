
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = DATA_DIR / "bls_validation_report.csv"

stability_file = DATA_DIR / "bls_stability_analysis.csv"
peaks_file = DATA_DIR / "unstable_bls_peak_analysis.csv"

stability = pd.read_csv(stability_file)
peaks = pd.read_csv(peaks_file)

report = stability.copy()

report["validation_status"] = "Requires further validation"

report["validation_reason"] = (
    "No convincing narrow transit identified in "
    "current phase-folded diagnostics"
)

report["period_stability"] = report[
    "period_difference_percent"
].apply(
    lambda x: (
        "Unstable"
        if x > 1
        else "Stable across quality policies"
    )
)

report["duration_warning"] = report[
    "duration_boundary_either"
].map({
    True: "Duration at search boundary",
    False: "No duration boundary detected"
})

report.to_csv(OUTPUT_FILE, index=False)

print("\n===== BLS VALIDATION REPORT =====")

print(
    report[[
        "kepid",
        "period_difference_percent",
        "period_stability",
        "duration_warning",
        "validation_status"
    ]].to_string(index=False)
)

print("\nStars evaluated:", len(report))
print(
    "Unstable periods:",
    (report["period_stability"] == "Unstable").sum()
)
print(
    "Duration boundary warnings:",
    report["duration_boundary_either"].sum()
)

print("\nReport saved to:", OUTPUT_FILE)
