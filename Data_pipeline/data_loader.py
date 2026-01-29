"""
data_loader.py
------------------------------------
Responsible for loading raw and external datasets
------------------------------------
"""

import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_RAW = BASE_DIR / "data" / "raw"
DATA_EXTERNAL = BASE_DIR / "data" / "external"


def load_engine_master():
    return pd.read_csv(DATA_RAW / "engine_master.csv")


def load_technician_master():
    return pd.read_csv(DATA_RAW / "technician_master.csv")


def load_diagnostics_matrix():
    return pd.read_csv(DATA_RAW / "diagnostics_matrix.csv")


def load_engine_test_results():
    return pd.read_csv(DATA_RAW / "engine_test_results_raw.csv")


def load_engine_specs():
    return pd.read_excel(DATA_EXTERNAL / "cummins_engine_specs.xlsx")
