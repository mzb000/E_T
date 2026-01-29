import streamlit as st
import pandas as pd
import plotly.express as px

def engine_view(diagnostics_df: pd.DataFrame):
    st.subheader("🔍 Engine Diagnostic Analysis")

    engine_model = st.selectbox(
        "Select Engine Model",
        options=["All"] + sorted(diagnostics_df["engine_model"].unique().tolist())
    )

    if engine_model != "All":
        diagnostics_df = diagnostics_df[
            diagnostics_df["engine_model"] == engine_model
        ]

    display_cols = [
        "engine_serial",
        "engine_model",
        "symptom",
        "root_cause",
        "skill_required",
        "repair_success",
        "confidence_score",
    ]

    display_cols = [c for c in display_cols if c in diagnostics_df.columns]

    st.dataframe(
        diagnostics_df[display_cols],
        width="stretch"
    )

    st.markdown("### 📊 Root Cause Distribution")
    if "root_cause" not in diagnostics_df.columns or diagnostics_df.empty:
        st.info("No root cause data available for the current selection.")
        return

    counts = (
        diagnostics_df["root_cause"]
        .dropna()
        .astype(str)
        .value_counts()
        .reset_index()
    )
    counts.columns = ["root_cause", "count"]
    counts = counts.sort_values(by="count", ascending=True)

    height = max(420, min(1600, 28 * int(counts.shape[0]) + 120))
    fig = px.bar(
        counts,
        x="count",
        y="root_cause",
        orientation="h",
        text="count",
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=10, b=10),
        yaxis_title="",
        xaxis_title="Count",
    )
    st.plotly_chart(fig, width="stretch")
