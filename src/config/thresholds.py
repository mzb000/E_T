"""
thresholds.py
-------------------------------------------------
Decision & Control Layer

Purpose:
- Technician performance evaluation
- Training decision rules
- Repeat failure detection
- Management-level alerts

This file CONNECTS with:
- diagnostics_enriched.csv
- technician_performance.csv
- training_recommendations.csv
-------------------------------------------------
"""

# =================================================
# TECHNICIAN PERFORMANCE EVALUATION THRESHOLDS
# =================================================

# Minimum number of jobs required before AI evaluates a technician
MIN_JOBS_REQUIRED_FOR_EVALUATION = 3

# Success / Failure limits
MIN_ACCEPTABLE_SUCCESS_RATE = 0.70     # 70%
MAX_ACCEPTABLE_FAILURE_RATE = 0.30     # 30%

# =================================================
# REPEAT FAILURE DETECTION
# =================================================

# Same skill + same symptom failures
REPEAT_FAILURE_COUNT_THRESHOLD = 2

# Same engine shows same issue repeatedly
ENGINE_REPEAT_ISSUE_THRESHOLD = 2

# =================================================
# TRAINING DECISION LOGIC
# =================================================

def is_training_required(
    total_jobs: int,
    successful_repairs: int,
    failed_repairs: int
) -> bool:
    """
    Core decision function used by training_recommender.py

    Logic (Explainable):
    1. Ignore technicians with insufficient data
    2. If success rate is too low → training required
    3. If failure rate is too high → training required
    """

    if total_jobs < MIN_JOBS_REQUIRED_FOR_EVALUATION:
        return False  # Not enough data to judge

    success_rate = successful_repairs / total_jobs
    failure_rate = failed_repairs / total_jobs

    if success_rate < MIN_ACCEPTABLE_SUCCESS_RATE:
        return True

    if failure_rate > MAX_ACCEPTABLE_FAILURE_RATE:
        return True

    return False


# =================================================
# CONFIDENCE SCORING (Explainable AI)
# =================================================

CONFIDENCE_LEVELS = {
    "HIGH": 0.85,
    "MEDIUM": 0.65,
    "LOW": 0.45
}

# =================================================
# MANAGEMENT ALERT THRESHOLDS
# =================================================

# If this many technicians need training → raise alert
MAX_TECHNICIANS_REQUIRING_TRAINING = 2

# If many failures on same engine model → highlight risk
ENGINE_MODEL_FAILURE_ALERT_THRESHOLD = 5

# =================================================
# UTILITY HELPERS
# =================================================

def calculate_success_rate(successful_repairs: int, total_jobs: int) -> float:
    if total_jobs == 0:
        return 0.0
    return round(successful_repairs / total_jobs, 2)


def calculate_failure_rate(failed_repairs: int, total_jobs: int) -> float:
    if total_jobs == 0:
        return 0.0
    return round(failed_repairs / total_jobs, 2)
