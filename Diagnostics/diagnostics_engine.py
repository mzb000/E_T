"""
diagnostics_engine.py
------------------------------------------------
Core Diagnostic Engine

Responsibilities:
- Analyze engine test data
- Predict root causes
- Attach required skills
- Prepare data for explainability & training logic
------------------------------------------------
"""

import pandas as pd
from src.config.constants import DIAGNOSTIC_RULES
from src.data_pipeline.feature_engineering import enrich_engine_tests


class DiagnosticsEngine:
    def __init__(self):
        self.rules = DIAGNOSTIC_RULES

    def run(self, engine_test_df: pd.DataFrame) -> pd.DataFrame:
        """
        Main entry point for diagnostics analysis
        """
        enriched_df = enrich_engine_tests(engine_test_df)
        return enriched_df
