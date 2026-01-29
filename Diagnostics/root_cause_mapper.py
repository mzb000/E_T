"""
root_cause_mapper.py
------------------------------------------------
Maps symptoms and engine models to root causes
------------------------------------------------
"""

from src.config.constants import DIAGNOSTIC_RULES


def map_root_cause(symptom: str, engine_model: str) -> dict:
    """
    Returns root cause details based on knowledge rules
    """
    key = (symptom, engine_model)

    rule = DIAGNOSTIC_RULES.get(key)

    if not rule:
        return {
            "root_cause": "Unknown",
            "skill_required": "Unknown",
            "confidence": 0.5
        }

    return rule
