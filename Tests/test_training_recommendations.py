import pandas as pd
from src.technician_analysis.training_recommender import generate_training_recommendations


def test_training_recommendation_generated():
    skill_gap_df = pd.DataFrame([
        {
            "technician_id": "T001",
            "skill_required": "Timing Belt",
            "total_jobs": 4,
            "successful_repairs": 0,
            "failed_repairs": 4,
            "success_rate": 0.0,
            "failure_rate": 1.0,
            "training_required": True
        }
    ])

    technician_master = pd.DataFrame([
        {
            "technician_id": "T001",
            "technician_name": "Ali Khan"
        }
    ])

    result = generate_training_recommendations(
        skill_gap_df,
        technician_master
    )

    assert result.iloc[0]["training_required"] == "YES"
    assert "Repeated failures" in result.iloc[0]["reason"]
