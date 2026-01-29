"""
feature_engineering.py
------------------------------------
Enriches data using diagnostics rules & engine specs
------------------------------------
"""

import pandas as pd
from src.config.constants import DIAGNOSTIC_RULES, ENGINE_MODELS


def enrich_engine_tests(engine_tests: pd.DataFrame) -> pd.DataFrame:
    """
    Adds:
    - root cause
    - required skill
    - confidence score
    """

    root_causes = []
    skills = []
    confidence_scores = []

    for _, row in engine_tests.iterrows():
        key = (row["symptom"], row["engine_model"])
        rule = DIAGNOSTIC_RULES.get(key, {})

        root_causes.append(rule.get("root_cause", "Unknown"))
        skills.append(rule.get("skill_required", "Unknown"))
        confidence_scores.append(rule.get("confidence", 0.5))

    engine_tests["root_cause"] = root_causes
    engine_tests["skill_required"] = skills
    engine_tests["confidence_score"] = confidence_scores

    return engine_tests


def add_engine_metadata(engine_tests: pd.DataFrame) -> pd.DataFrame:
    """
    Adds engine category & critical skill
    """

    engine_tests["engine_category"] = engine_tests["engine_model"].apply(
        lambda x: ENGINE_MODELS.get(x, {}).get("category", "Unknown")
    )

    engine_tests["engine_critical_skill"] = engine_tests["engine_model"].apply(
        lambda x: ENGINE_MODELS.get(x, {}).get("critical_skill", "Unknown")
    )

    return engine_tests
