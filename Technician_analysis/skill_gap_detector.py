"""
skill_gap_detector.py
------------------------------------------------
Detects technician skill gaps using thresholds
------------------------------------------------
"""

import pandas as pd
from src.config.thresholds import (
    MIN_JOBS_REQUIRED_FOR_EVALUATION,
    MIN_ACCEPTABLE_SUCCESS_RATE,
    MAX_ACCEPTABLE_FAILURE_RATE,
)


def detect_skill_gap(performance_df: pd.DataFrame) -> pd.DataFrame:
    """
    Flags technicians with potential skill gaps
    """

    def needs_training(row):
        if row["total_jobs"] < MIN_JOBS_REQUIRED_FOR_EVALUATION:
            return False

        if row["success_rate"] < MIN_ACCEPTABLE_SUCCESS_RATE:
            return True

        if row["failure_rate"] > MAX_ACCEPTABLE_FAILURE_RATE:
            return True

        return False

    performance_df["training_required"] = performance_df.apply(
        needs_training, axis=1
    )

    return performance_df
