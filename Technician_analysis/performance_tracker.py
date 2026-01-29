"""
performance_tracker.py
------------------------------------------------
Calculates technician-level performance metrics
------------------------------------------------
"""

import pandas as pd


def calculate_technician_performance(diagnostics_enriched: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregates technician performance from diagnostics_enriched.csv
    """

    grouped = diagnostics_enriched.groupby(
        ["technician_id", "skill_required"], as_index=False
    ).agg(
        total_jobs=("test_id", "count"),
        successful_repairs=("repair_success", "sum")
    )

    grouped["failed_repairs"] = (
        grouped["total_jobs"] - grouped["successful_repairs"]
    )

    grouped["success_rate"] = (
        grouped["successful_repairs"] / grouped["total_jobs"]
    ).round(2)

    grouped["failure_rate"] = (
        grouped["failed_repairs"] / grouped["total_jobs"]
    ).round(2)

    return grouped
