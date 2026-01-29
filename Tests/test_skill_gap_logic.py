import pandas as pd
from src.technician_analysis.skill_gap_detector import detect_skill_gap


def test_skill_gap_detected_for_low_success_rate():
    df = pd.DataFrame([
        {
            "technician_id": "T001",
            "skill_required": "Timing Belt",
            "total_jobs": 4,
            "successful_repairs": 0,
            "failed_repairs": 4,
            "success_rate": 0.0,
            "failure_rate": 1.0
        }
    ])

    result = detect_skill_gap(df)

    assert result.iloc[0]["training_required"] is True


def test_skill_gap_not_detected_for_good_performance():
    df = pd.DataFrame([
        {
            "technician_id": "T002",
            "skill_required": "Valve Sealing",
            "total_jobs": 5,
            "successful_repairs": 5,
            "failed_repairs": 0,
            "success_rate": 1.0,
            "failure_rate": 0.0
        }
    ])

    result = detect_skill_gap(df)

    assert result.iloc[0]["training_required"] is False
