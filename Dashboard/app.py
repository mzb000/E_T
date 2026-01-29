import streamlit as st
import pandas as pd
import os
import inspect

from kpi_cards import show_kpis
from engine_view import engine_view
from technician_view import technician_view
from filters import sidebar_filters
from src.llm.ollama_client import OllamaError, ollama_is_available, ollama_list_models, ollama_structured_answer
from src.config.constants import DIAGNOSTIC_RULES
from src.technician_analysis.case_recommender import assess_recurrence_and_training, suggest_technician

st.set_page_config(
    page_title="Cummins AI Diagnostic & Training Dashboard",
    layout="wide"
)

st.markdown(
    """
    <style>
      .block-container { padding-top: 1.2rem; padding-bottom: 2.5rem; }
      [data-testid="stMetricValue"] { font-size: 1.35rem; }
      [data-testid="stMetricLabel"] { font-size: 0.85rem; opacity: 0.85; }
      div[data-testid="stTabs"] button { font-weight: 600; }
      .cummins-card { border: 1px solid rgba(49,51,63,0.16); border-radius: 14px; padding: 1rem 1.1rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🚛 Cummins AI Diagnostic & Training Dashboard")

if st.sidebar.button("Clear cache"):
    st.cache_data.clear()
    st.rerun()

# Load processed data
@st.cache_data
def load_data(_diagnostics_mtime: float, _technician_perf_mtime: float, _training_mtime: float):
    try:
        diagnostics = pd.read_csv("Processed/diagnostics_enriched.csv")
        technician_perf = pd.read_csv("Processed/technician_performance.csv")
        training = pd.read_csv("Processed/training_recommendations.csv")

        if "confidence_score" not in diagnostics.columns:
            def _confidence_for_row(row):
                rule = DIAGNOSTIC_RULES.get((row.get("symptom"), row.get("engine_model")))
                if isinstance(rule, dict) and "confidence" in rule:
                    return rule.get("confidence")
                return 0.5

            diagnostics["confidence_score"] = diagnostics.apply(_confidence_for_row, axis=1)

        return diagnostics, technician_perf, training
    except FileNotFoundError as exc:
        st.error(
            "Required processed CSV files were not found. "
            "Expected them under the 'Processed/' folder."
        )
        st.stop()
    except Exception as exc:
        st.error("Failed to load dashboard data.")
        st.exception(exc)
        st.stop()

diagnostics_path = "Processed/diagnostics_enriched.csv"
technician_perf_path = "Processed/technician_performance.csv"
training_path = "Processed/training_recommendations.csv"

diagnostics_mtime = os.path.getmtime(diagnostics_path)
technician_perf_mtime = os.path.getmtime(technician_perf_path)
training_mtime = os.path.getmtime(training_path)

diagnostics_df, technician_perf_df, training_df = load_data(
    diagnostics_mtime,
    technician_perf_mtime,
    training_mtime,
)


@st.cache_data
def load_reference_data(_engine_mtime: float, _tech_mtime: float, _raw_mtime: float):
    engine_master = pd.read_csv("Data/engine_master.csv")
    technician_master = pd.read_csv("Data/technician_master.csv")
    engine_tests_raw = pd.read_csv("Data/engine_test_results_raw.csv")
    return engine_master, technician_master, engine_tests_raw


engine_master_path = "Data/engine_master.csv"
technician_master_path = "Data/technician_master.csv"
engine_tests_raw_path = "Data/engine_test_results_raw.csv"

engine_master_mtime = os.path.getmtime(engine_master_path)
technician_master_mtime = os.path.getmtime(technician_master_path)
engine_tests_raw_mtime = os.path.getmtime(engine_tests_raw_path)

engine_master_df, technician_master_df, engine_tests_raw_df = load_reference_data(
    engine_master_mtime,
    technician_master_mtime,
    engine_tests_raw_mtime,
)

with st.sidebar.expander("Status", expanded=False):
    st.caption("Runtime checks")
    st.write(f"Diagnostics rows: {diagnostics_df.shape[0]}")
    st.write(f"Technician performance rows: {technician_perf_df.shape[0]}")
    st.write(f"Training recommendations rows: {training_df.shape[0]}")
    st.write(f"Ollama reachable: {ollama_is_available()}")

# Sidebar filters
filtered_diagnostics = sidebar_filters(diagnostics_df)

# KPI section
show_kpis(filtered_diagnostics, technician_perf_df, training_df)

st.divider()

# Tabs
tab1, tab2, tab3 = st.tabs(["🛠 Engine Diagnostics", "👨‍🔧 Technician Performance", "🤖 AI Assistant"])

with tab1:
    engine_view(filtered_diagnostics)

with tab2:
    technician_view(technician_perf_df, training_df)

with tab3:
    st.subheader("🤖 AI Assistant")

    if "ai_question" not in st.session_state:
        st.session_state.ai_question = ""
    if "ai_last_answer" not in st.session_state:
        st.session_state.ai_last_answer = None
    if "ai_last_suggestion" not in st.session_state:
        st.session_state.ai_last_suggestion = None
    if "ai_last_assessment" not in st.session_state:
        st.session_state.ai_last_assessment = None
    if "ai_last_error" not in st.session_state:
        st.session_state.ai_last_error = None

    default_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    default_model = os.getenv("OLLAMA_MODEL", "qwen3-coder:480b-cloud")

    left, right = st.columns([1.05, 1])

    with left:
        st.markdown("#### Inputs")

        st.session_state.ai_question = st.text_area(
            "Question",
            value=st.session_state.ai_question,
            placeholder="Example: Based on current filters, what are top root causes and the best next actions?",
            height=130,
        )

        st.markdown("#### Technician suggestion & training")

        symptom_options = sorted(
            diagnostics_df.get("symptom", pd.Series(dtype=str)).dropna().unique().tolist()
        )
        engine_serial_options = sorted(
            engine_master_df.get("engine_serial", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()
        )
        technician_id_options = sorted(
            technician_master_df.get("technician_id", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()
        )

        with st.form("tech_workflow_form", clear_on_submit=False):
            ccase1, ccase2 = st.columns(2)
            with ccase1:
                case_engine_serial = st.selectbox(
                    "Engine Serial",
                    options=engine_serial_options if engine_serial_options else [""],
                    index=0,
                )
            with ccase2:
                case_symptom = st.selectbox(
                    "Symptom",
                    options=symptom_options if symptom_options else ["Black Smoke"],
                    index=0,
                )

            last_tech = st.session_state.get("last_suggested_tech_id", "")
            default_tech_index = technician_id_options.index(last_tech) if last_tech in technician_id_options else 0
            tech_id_for_assessment = st.selectbox(
                "Technician ID",
                options=technician_id_options if technician_id_options else [""],
                index=default_tech_index,
            )

            recurrence_days = st.number_input(
                "Recurrence window (days)",
                min_value=7,
                max_value=180,
                value=60,
                step=7,
            )

            b1, b2 = st.columns(2)
            with b1:
                suggest_btn = st.form_submit_button("Suggest Technician", use_container_width=True)
            with b2:
                assess_btn = st.form_submit_button("Assess Recurrence & Training", use_container_width=True)

        if suggest_btn:
            try:
                st.session_state.ai_last_error = None
                if not str(case_engine_serial).strip():
                    raise ValueError("Engine Serial is required.")

                suggestion = suggest_technician(
                    engine_serial=str(case_engine_serial).strip(),
                    symptom=str(case_symptom).strip(),
                    engine_master=engine_master_df,
                    technician_master=technician_master_df,
                    engine_tests_raw=engine_tests_raw_df,
                )
                st.session_state.ai_last_suggestion = suggestion
                st.session_state["last_suggested_tech_id"] = suggestion.suggested_technician_id
                st.session_state["last_suggested_skill"] = suggestion.skill_required
            except Exception as exc:
                st.session_state.ai_last_error = "Failed to generate technician suggestion."
                st.session_state.ai_last_suggestion = None
                st.exception(exc)

        if assess_btn:
            try:
                st.session_state.ai_last_error = None
                if not str(case_engine_serial).strip():
                    raise ValueError("Engine Serial is required.")
                if not str(tech_id_for_assessment).strip():
                    raise ValueError("Technician ID is required.")

                assessment = assess_recurrence_and_training(
                    engine_serial=str(case_engine_serial).strip(),
                    symptom=str(case_symptom).strip(),
                    technician_id=str(tech_id_for_assessment).strip(),
                    engine_master=engine_master_df,
                    technician_master=technician_master_df,
                    engine_tests_raw=engine_tests_raw_df,
                    recurrence_window_days=int(recurrence_days),
                )
                st.session_state.ai_last_assessment = assessment
            except Exception as exc:
                st.session_state.ai_last_error = "Failed to assess recurrence/training."
                st.session_state.ai_last_assessment = None
                st.exception(exc)

        if st.session_state.ai_last_error:
            st.error(st.session_state.ai_last_error)

        if st.session_state.ai_last_suggestion is not None:
            suggestion = st.session_state.ai_last_suggestion
            st.markdown('<div class="cummins-card">', unsafe_allow_html=True)
            st.markdown("#### Suggested technician")
            st.write(
                f"Engine: {suggestion.engine_serial} | Model: {suggestion.engine_model} | Symptom: {suggestion.symptom}"
            )
            st.write(
                f"Root cause: {suggestion.root_cause} | Skill required: {suggestion.skill_required} | Confidence: {suggestion.confidence:.2f}"
            )
            st.write(
                f"Suggested technician: {suggestion.suggested_technician_id} ({suggestion.suggested_technician_name})"
            )
            st.write(suggestion.reason)
            st.markdown("</div>", unsafe_allow_html=True)

        if st.session_state.ai_last_assessment is not None:
            assessment = st.session_state.ai_last_assessment
            st.markdown('<div class="cummins-card">', unsafe_allow_html=True)
            st.markdown("#### Training recommendation")
            st.write(
                f"Engine: {assessment.engine_serial} | Model: {assessment.engine_model} | Symptom: {assessment.symptom}"
            )
            st.write(
                f"Technician: {assessment.technician_id} ({assessment.technician_name or 'Unknown'}) | Skill: {assessment.skill_required}"
            )
            st.write(f"Training required: {'YES' if assessment.training_required else 'NO'}")
            st.write(assessment.reason)
            st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("#### Provider & speed")

        base_url = st.text_input("Ollama Server", value=default_base_url)
        installed_models = ollama_list_models(base_url=base_url)
        if installed_models:
            model_name = st.selectbox("Model", options=installed_models, index=0)
        else:
            model_name = st.text_input("Model", value=default_model)

        reachable = ollama_is_available(base_url=base_url)
        if reachable:
            st.caption("Server reachable.")
        else:
            st.warning("Server not reachable. Verify URL / network / auth (if your cloud Ollama needs it).")

        timeout_seconds = st.number_input("Timeout (sec)", min_value=10, max_value=240, value=60, step=10)

        @st.cache_data(show_spinner=False)
        def _cached_ai_answer(
            _question: str,
            _context: str,
            _model: str,
            _base_url: str,
            _timeout_seconds: int,
        ):
            kwargs = {
                "question": _question,
                "context": _context,
                "model": _model,
                "base_url": _base_url,
            }

            sig = inspect.signature(ollama_structured_answer)
            if "timeout_seconds" in sig.parameters:
                kwargs["timeout_seconds"] = _timeout_seconds
            if "options" in sig.parameters:
                kwargs["options"] = {}

            return ollama_structured_answer(**kwargs)

        def _build_compact_context() -> str:
            models = sorted(filtered_diagnostics.get("engine_model", pd.Series(dtype=str)).dropna().unique().tolist())
            symptoms = (
                filtered_diagnostics.get("symptom", pd.Series(dtype=str)).dropna().value_counts().head(6)
            )
            root_causes = (
                filtered_diagnostics.get("root_cause", pd.Series(dtype=str)).dropna().value_counts().head(6)
            )
            training_counts = (
                training_df.get("training_required", pd.Series(dtype=str)).astype(str).str.upper().value_counts()
                if "training_required" in training_df.columns
                else pd.Series(dtype=int)
            )

            return (
                "Filtered diagnostics snapshot:\n"
                f"- rows: {filtered_diagnostics.shape[0]}\n"
                f"- engine models: {models[:8]}\n\n"
                "Top symptoms (count):\n"
                f"{symptoms.to_string()}\n\n"
                "Top root causes (count):\n"
                f"{root_causes.to_string()}\n\n"
                "Training required summary (YES/NO):\n"
                f"{training_counts.to_string()}\n"
            )

        ask = st.button(
            "Generate",
            type="primary",
            use_container_width=True,
            disabled=(not bool(st.session_state.ai_question.strip())) or (not reachable),
        )

        if ask:
            context = _build_compact_context()
            with st.spinner("Generating..."):
                try:
                    answer = _cached_ai_answer(
                        st.session_state.ai_question.strip(),
                        context,
                        model_name.strip(),
                        base_url.strip() if base_url.strip() else default_base_url,
                        int(timeout_seconds),
                    )

                    st.session_state.ai_last_answer = answer

                except OllamaError as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error("Unexpected error while generating the AI response.")
                    st.exception(exc)

        if st.session_state.ai_last_answer is not None:
            answer = st.session_state.ai_last_answer
            st.markdown('<div class="cummins-card">', unsafe_allow_html=True)
            st.markdown(f"### {answer.get('title', 'AI Assistant')}")
            st.write(answer.get("summary", ""))
            st.markdown("</div>", unsafe_allow_html=True)

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("#### Key Findings")
                for item in answer.get("key_findings", []) or []:
                    st.write(f"- {item}")
            with c2:
                st.markdown("#### Recommended Actions")
                for item in answer.get("recommended_actions", []) or []:
                    st.write(f"- {item}")

            c3, c4 = st.columns(2)
            with c3:
                st.markdown("#### Risks")
                for item in answer.get("risks", []) or []:
                    st.write(f"- {item}")
            with c4:
                st.markdown("#### Follow-ups")
                for item in answer.get("follow_ups", []) or []:
                    st.write(f"- {item}")
