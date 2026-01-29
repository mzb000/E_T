"""
data_cleaner.py
------------------------------------
Cleans and validates incoming datasets
------------------------------------
"""

import pandas as pd


def clean_engine_tests(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans engine test results:
    - Remove duplicates
    - Normalize text
    - Handle missing values
    """

    df = df.drop_duplicates()

    text_cols = ["engine_model", "symptom", "technician_id", "skill_used"]
    for col in text_cols:
        df[col] = df[col].str.strip()

    df["repair_success"] = df["repair_success"].fillna(0).astype(int)

    return df


def clean_diagnostics_matrix(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates()
    df["engine_model"] = df["engine_model"].str.strip()
    df["symptom"] = df["symptom"].str.strip()
    return df
