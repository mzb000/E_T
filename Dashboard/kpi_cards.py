import streamlit as st

def show_kpis(diagnostics_df, technician_perf_df, training_df):
    col1, col2, col3, col4, col5 = st.columns(5)

    total_engines = diagnostics_df["engine_serial"].nunique()
    issues = diagnostics_df[diagnostics_df["repair_success"] == 0].shape[0]
    black_smoke_cases = diagnostics_df[
        diagnostics_df["symptom"] == "Black Smoke"
    ].shape[0]
    success_rate = diagnostics_df["repair_success"].mean()
    training_needed = training_df[
        training_df["training_required"] == "YES"
    ].shape[0]

    col1.metric("Engines Tested", total_engines)
    col2.metric("Detected Issues", issues)
    col3.metric("Black Smoke Cases", black_smoke_cases)
    col4.metric("Overall Success Rate", f"{success_rate:.0%}")
    col5.metric("Technicians Needing Training", training_needed)
