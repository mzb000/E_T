"""
training_recommender.py
------------------------------------------------
Generates explainable training recommendations
------------------------------------------------
"""

import pandas as pd
from src.config.constants import EXPLANATION_TEMPLATES


def generate_training_recommendations(
    skill_gap_df: pd.DataFrame,
    technician_master: pd.DataFrame
) -> pd.DataFrame:
    """
    Produces final training_recommendations.csv
    """

    merged = skill_gap_df.merge(
        technician_master,
        on="technician_id",
        how="left"
    )

    recommendations = []

    for _, row in merged.iterrows():
        if row["training_required"]:
            reason = EXPLANATION_TEMPLATES["training_explanation"].format(
                skill=row["skill_required"]
            )
        else:
            reason = "Performance within acceptable limits"

        recommendations.append({
            "technician_id": row["technician_id"],
            "technician_name": row["technician_name"],
            "skill_area": row["skill_required"],
            "training_required": "YES" if row["training_required"] else "NO",
            "reason": reason
        })

    return pd.DataFrame(recommendations)
