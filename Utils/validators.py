"""
validators.py
------------------------------------
Validates incoming data before AI processing
------------------------------------
"""

import pandas as pd


def validate_required_columns(df: pd.DataFrame, required_columns: list, df_name: str):
    """
    Ensures dataframe has all required columns
    """
    missing = set(required_columns) - set(df.columns)
    if missing:
        raise ValueError(
            f"{df_name} is missing required columns: {missing}"
        )


def validate_non_empty(df: pd.DataFrame, df_name: str):
    """
    Ensures dataframe is not empty
    """
    if df.empty:
        raise ValueError(f"{df_name} is empty and cannot be processed")


def validate_success_flag(df: pd.DataFrame):
    """
    Ensures repair_success column is binary
    """
    if not df["repair_success"].isin([0, 1]).all():
        raise ValueError("repair_success must contain only 0 or 1")
