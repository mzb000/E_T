import streamlit as st
import pandas as pd

def technician_view(perf_df: pd.DataFrame, training_df: pd.DataFrame):
    st.subheader("👨‍🔧 Technician Performance & Training")

    if "skill_required" not in perf_df.columns and "primary_skill" in perf_df.columns:
        perf_df = perf_df.rename(columns={"primary_skill": "skill_required"})

    st.markdown("### Technician Performance Summary")

    perf_cols = [
        "technician_id",
        "technician_name",
        "skill_required",
        "total_jobs",
        "successful_repairs",
        "failed_repairs",
        "success_rate",
    ]
    perf_cols = [c for c in perf_cols if c in perf_df.columns]

    st.dataframe(
        perf_df[perf_cols],
        width="stretch"
    )

    st.markdown("### 🎓 Training Recommendations")
    st.dataframe(
        training_df[
            [
                "technician_name",
                "skill_area",
                "training_required",
                "reason"
            ]
        ],
        width="stretch"
    )

    st.markdown("### Training Required Overview")
    st.bar_chart(
        training_df["training_required"].value_counts()
    )
