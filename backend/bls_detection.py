
import io
import time

import numpy as np
import pandas as pd

from astropy.timeseries import BoxLeastSquares


# ==========================================
# ASTRODETECT AI - BLS DETECTION ENGINE
# ==========================================

MIN_PERIOD_DAYS = 0.5
MAX_PERIOD_DAYS = 30.0

DURATIONS_DAYS = np.arange(0.05, 0.301, 0.025)

# Controlled frequency-grid sizes
COARSE_TRIALS = 5000
FINE_TRIALS = 1500
REFINEMENT_RADIUS = 5

MAX_PHASE_POINTS = 1000
BLS_OVERSAMPLE = 5


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def safe_float(value):
    result = float(value)
    return result if np.isfinite(result) else None


def create_phase_preview(phase, flux):
    order = np.argsort(phase)
    phase = phase[order]
    flux = flux[order]

    sample_size = min(MAX_PHASE_POINTS, len(phase))
    indices = np.linspace(
        0, len(phase) - 1, sample_size, dtype=int
    )

    return [
        {
            "phase": float(phase[i]),
            "flux": float(flux[i])
        }
        for i in indices
    ]


def get_best_candidate(periodogram):
    powers = np.asarray(periodogram.power, dtype=np.float64)
    finite_indices = np.flatnonzero(np.isfinite(powers))

    if len(finite_indices) == 0:
        raise ValueError("BLS could not find a finite periodogram power.")

    best_index = int(
        finite_indices[np.argmax(powers[finite_indices])]
    )

    return {
        "period": float(periodogram.period[best_index]),
        "power": float(periodogram.power[best_index]),
        "duration": float(periodogram.duration[best_index]),
        "transit_time": float(periodogram.transit_time[best_index]),
        "depth": float(periodogram.depth[best_index]),
        "depth_snr": float(periodogram.depth_snr[best_index]),
    }


# ==========================================
# EXOPLANET CANDIDATE VALIDATION
# ==========================================

def validate_candidate(
    period,
    duration,
    depth,
    depth_snr,
    bls_power,
    observations,
    baseline
):
    """
    Apply preliminary quality checks to a BLS candidate.

    These checks are screening rules, not a scientifically
    validated exoplanet classification model.
    """

    checks = {
        "valid_period": bool(
            np.isfinite(period) and MIN_PERIOD_DAYS <= period <= MAX_PERIOD_DAYS
        ),
        "valid_duration": bool(
            np.isfinite(duration) and duration > 0
        ),
        "positive_transit_depth": bool(
            np.isfinite(depth) and depth > 0
        ),
        "sufficient_observations": bool(
            observations >= 100
        ),
        "sufficient_time_baseline": bool(
            np.isfinite(baseline) and baseline >= 2 * period
        ),
        "finite_bls_power": bool(
            np.isfinite(bls_power)
        ),
        "finite_depth_snr": bool(
            np.isfinite(depth_snr)
        )
    }

    passed_checks = sum(checks.values())
    total_checks = len(checks)

    # Conservative preliminary screening.
    if not all(checks.values()):
        classification = "Needs further investigation"
        explanation = (
            "One or more basic candidate quality checks failed."
        )

    elif depth_snr < 3:
        classification = "Weak signal"
        explanation = (
            "The transit depth signal-to-noise ratio is very low. "
            "The detected signal is not convincing."
        )

    elif depth_snr < 7:
        classification = "Needs further investigation"
        explanation = (
            "The signal has moderate statistical strength, "
            "but requires additional validation."
        )

    else:
        classification = "Promising candidate"
        explanation = (
            "The signal passes preliminary screening and has "
            "a relatively stronger depth SNR. Independent "
            "validation is still required."
        )

    return {
        "classification": classification,
        "explanation": explanation,
        "passed_checks": int(passed_checks),
        "total_checks": int(total_checks),
        "checks": checks,
        "validation_type": "Preliminary rule-based screening"
    }


# ==========================================
# MAIN BLS DETECTION FUNCTION
# ==========================================

def detect_transit(file_bytes: bytes) -> dict:

    start_time = time.perf_counter()

    # 1. READ CSV
    try:
        df = pd.read_csv(io.BytesIO(file_bytes))
    except Exception as exc:
        raise ValueError(
            f"Could not read CSV file: {exc}"
        ) from exc

    if df.empty:
        raise ValueError("The CSV contains no observations.")

    df.columns = [
        str(column).strip().lower()
        for column in df.columns
    ]

    required = ["time", "flux"]
    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing)
        )

    original_rows = len(df)

    # 2. CONVERT TO NUMERIC
    time_values = pd.to_numeric(
        df["time"], errors="coerce"
    ).to_numpy(dtype=np.float64)

    flux = pd.to_numeric(
        df["flux"], errors="coerce"
    ).to_numpy(dtype=np.float64)

    # 3. REMOVE INVALID OBSERVATIONS
    valid_mask = np.isfinite(time_values) & np.isfinite(flux)

    time_values = time_values[valid_mask]
    flux = flux[valid_mask]

    if len(time_values) < 100:
        raise ValueError(
            "At least 100 valid observations are required."
        )

    # 4. SORT AND REMOVE DUPLICATES
    order = np.argsort(time_values)
    time_values = time_values[order]
    flux = flux[order]

    unique_mask = np.concatenate(
        ([True], np.diff(time_values) != 0)
    )

    time_values = time_values[unique_mask]
    flux = flux[unique_mask]

    if len(time_values) < 100:
        raise ValueError(
            "At least 100 unique observations are required."
        )

    # 5. VALIDATE TIME BASELINE
    baseline = float(time_values[-1] - time_values[0])

    if not np.isfinite(baseline) or baseline <= MIN_PERIOD_DAYS:
        raise ValueError("Observation baseline is too short.")

    maximum_period = min(
        MAX_PERIOD_DAYS,
        baseline / 2.0
    )

    if maximum_period <= MIN_PERIOD_DAYS:
        raise ValueError("Insufficient time coverage for BLS.")

    # 6. NORMALIZE FLUX
    median_flux = float(np.median(flux))

    if not np.isfinite(median_flux) or median_flux <= 0:
        raise ValueError("Flux must have a positive finite median.")

    normalized_flux = flux / median_flux

    if not np.all(np.isfinite(normalized_flux)):
        raise ValueError("Normalized flux contains invalid values.")

    # 7. INITIALIZE BLS
    try:
        bls = BoxLeastSquares(time_values, normalized_flux)
    except Exception as exc:
        raise ValueError(
            f"Could not initialize BLS: {exc}"
        ) from exc

    # 8. COARSE FREQUENCY SEARCH
    search_start = time.perf_counter()

    minimum_frequency = 1.0 / maximum_period
    maximum_frequency = 1.0 / MIN_PERIOD_DAYS

    coarse_frequencies = np.linspace(
        minimum_frequency,
        maximum_frequency,
        COARSE_TRIALS
    )

    coarse_periods = 1.0 / coarse_frequencies

    try:
        coarse_result = bls.power(
            coarse_periods,
            DURATIONS_DAYS,
            method="fast",
            oversample=BLS_OVERSAMPLE
        )

        coarse_best = get_best_candidate(coarse_result)

    except Exception as exc:
        raise ValueError(
            f"Coarse BLS search failed: {exc}"
        ) from exc

    # 9. FINE SEARCH AROUND THE BEST COARSE CANDIDATE
    coarse_spacing = (
        coarse_frequencies[1] - coarse_frequencies[0]
    )

    best_frequency = 1.0 / coarse_best["period"]

    lower_frequency = max(
        minimum_frequency,
        best_frequency - REFINEMENT_RADIUS * coarse_spacing
    )

    upper_frequency = min(
        maximum_frequency,
        best_frequency + REFINEMENT_RADIUS * coarse_spacing
    )

    fine_frequencies = np.linspace(
        lower_frequency,
        upper_frequency,
        FINE_TRIALS
    )

    fine_periods = 1.0 / fine_frequencies

    try:
        fine_result = bls.power(
            fine_periods,
            DURATIONS_DAYS,
            method="fast",
            oversample=BLS_OVERSAMPLE
        )

        fine_best = get_best_candidate(fine_result)

    except Exception as exc:
        raise ValueError(
            f"Fine BLS search failed: {exc}"
        ) from exc

    search_time = time.perf_counter() - search_start

    # 10. USE THE STRONGEST RESULT FROM BOTH SEARCHES
    best = (
        fine_best
        if fine_best["power"] >= coarse_best["power"]
        else coarse_best
    )

    best_period = best["period"]
    best_power = best["power"]
    best_duration = best["duration"]
    transit_time = best["transit_time"]
    transit_depth = best["depth"]
    depth_snr = best["depth_snr"]

    if (
        not np.isfinite(best_period)
        or best_period <= 0
        or not np.isfinite(best_duration)
        or best_duration <= 0
    ):
        raise ValueError("BLS returned invalid candidate parameters.")

    # 11. PHASE-FOLDED DATA
    phase = (
        (
            time_values - transit_time + best_period / 2.0
        ) % best_period
    ) / best_period - 0.5

    phase_preview = create_phase_preview(
        phase,
        normalized_flux
    )

    # 12. PERFORMANCE INFORMATION
    elapsed_seconds = time.perf_counter() - start_time
    valid_observations = len(time_values)

    # 12A. CANDIDATE VALIDATION
    validation = validate_candidate(
        period=best_period,
        duration=best_duration,
        depth=transit_depth,
        depth_snr=depth_snr,
        bls_power=best_power,
        observations=valid_observations,
        baseline=baseline
    )


    # 13. RETURN RESULTS
    return {
        "status": "success",
        "analysis_type": "Box Least Squares",

        "observations_used": int(valid_observations),
        "observations_removed": int(
            original_rows - valid_observations
        ),

        "time_baseline_days": safe_float(baseline),

        "search_period_min_days": MIN_PERIOD_DAYS,
        "search_period_max_days": safe_float(maximum_period),

        "best_period_days": safe_float(best_period),
        "transit_epoch": safe_float(transit_time),

        "transit_duration_days": safe_float(best_duration),
        "transit_duration_hours": safe_float(
            best_duration * 24.0
        ),

        "transit_depth": safe_float(transit_depth),
        "transit_depth_ppm": safe_float(
            transit_depth * 1_000_000.0
        ),

        "bls_power": safe_float(best_power),
        "depth_snr": safe_float(depth_snr),

        "candidate_validation": validation,
        "candidate_classification": validation["classification"],
        "validation_explanation": validation["explanation"],
        "validation_checks_passed": validation["passed_checks"],
        "validation_checks_total": validation["total_checks"],


        "duration_trials": int(len(DURATIONS_DAYS)),

        # Retained for compatibility with the previous dashboard.
        "frequency_factor": 3.0,

        "coarse_period_trials": COARSE_TRIALS,
        "fine_period_trials": FINE_TRIALS,
        "period_search_method": "Coarse-to-fine frequency grid",

        "periodogram_search_time_seconds": safe_float(search_time),
        "processing_time_seconds": safe_float(elapsed_seconds),

        "phase_preview": phase_preview,

        "interpretation": (
            "The strongest periodic transit-like signal was "
            "identified using a coarse-to-fine Box Least Squares "
            "search. The search uses a controlled frequency grid "
            "and refines around the strongest coarse candidate. "
            "Signals outside the refined region may be missed. "
            "Independent validation and a broader, finer search "
            "are required. This result does not confirm an exoplanet."
        )
    }
