import pandas as pd
from src.diagnostics.diagnostics_engine import DiagnosticsEngine


def test_diagnostics_engine_black_smoke_qsk60():
    data = pd.DataFrame([
        {
            "test_id": "T1",
            "engine_serial": "ENG001",
            "engine_model": "QSK60",
            "symptom": "Black Smoke",
            "technician_id": "T001",
            "skill_used": "Timing Belt",
            "repair_success": 0
        }
    ])

    engine = DiagnosticsEngine()
    result = engine.run(data)

    assert result.iloc[0]["root_cause"] == "Timing belt misalignment"
    assert result.iloc[0]["skill_required"] == "Timing Belt"
    assert result.iloc[0]["confidence_score"] >= 0.8
