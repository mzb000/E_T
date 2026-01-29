"""
explainability.py
------------------------------------------------
Explainable AI layer

Converts AI decisions into plain business language
------------------------------------------------
"""

from src.config.constants import EXPLANATION_TEMPLATES


def explain_root_cause(symptom, engine_model, root_cause):
    """
    Generates a human-readable explanation
    """
    return EXPLANATION_TEMPLATES["root_cause_explanation"].format(
        symptom=symptom,
        engine_model=engine_model,
        root_cause=root_cause
    )


def explain_training_recommendation(technician_name, skill):
    """
    Explanation for training recommendations
    """
    return EXPLANATION_TEMPLATES["training_explanation"].format(
        skill=skill
    )
