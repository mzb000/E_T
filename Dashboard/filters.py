import streamlit as st
import pandas as pd

def sidebar_filters(diagnostics_df: pd.DataFrame) -> pd.DataFrame:
    engine_options = sorted(diagnostics_df["engine_model"].dropna().unique().tolist())
    symptom_options = sorted(diagnostics_df["symptom"].dropna().unique().tolist())

    if "filter_engine_model" not in st.session_state:
        st.session_state["filter_engine_model"] = engine_options
    if "filter_symptom" not in st.session_state:
        st.session_state["filter_symptom"] = symptom_options

    with st.sidebar.expander("🔧 Filters", expanded=True):
        action_col1, action_col2 = st.columns(2)
        with action_col1:
            if st.button("Select all", use_container_width=True):
                st.session_state["filter_engine_model"] = engine_options
                st.session_state["filter_symptom"] = symptom_options
                st.rerun()
        with action_col2:
            if st.button("Clear", use_container_width=True):
                st.session_state["filter_engine_model"] = []
                st.session_state["filter_symptom"] = []
                st.rerun()

        st.divider()

        engine_model = st.multiselect(
            "Engine Model",
            options=engine_options,
            key="filter_engine_model",
        )

        symptom = st.multiselect(
            "Symptom",
            options=symptom_options,
            key="filter_symptom",
        )

    if not engine_model or not symptom:
        return diagnostics_df.iloc[0:0]

    return diagnostics_df[
        (diagnostics_df["engine_model"].isin(engine_model))
        & (diagnostics_df["symptom"].isin(symptom))
    ]
