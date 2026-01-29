"""
model_utils.py
------------------------------------------------
Utility helpers for AI models
------------------------------------------------
"""

import json


def safe_json_parse(response_text: str) -> dict:
    """
    Safely parses JSON from LLM response
    """
    try:
        return json.loads(response_text)
    except Exception:
        return {
            "error": "Invalid JSON returned by model",
            "raw_response": response_text
        }


def clamp_confidence(value: float) -> float:
    """
    Ensures confidence score stays between 0 and 1
    """
    return max(0.0, min(1.0, round(value, 2)))
