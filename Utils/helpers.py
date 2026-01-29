"""
helpers.py
------------------------------------
Reusable helper functions
------------------------------------
"""

from datetime import datetime


def safe_divide(numerator, denominator, default=0.0):
    """
    Prevents division by zero
    """
    if denominator == 0:
        return default
    return round(numerator / denominator, 2)


def format_percentage(value: float) -> str:
    """
    Converts float to percentage string
    """
    return f"{value * 100:.0f}%"


def current_timestamp() -> str:
    """
    Returns current timestamp
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
