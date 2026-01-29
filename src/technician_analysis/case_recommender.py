from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import pandas as pd

from src.config.constants import DIAGNOSTIC_RULES, EXPLANATION_TEMPLATES


@dataclass(frozen=True)
class TechnicianSuggestion:
    engine_serial: str
    engine_model: str
    symptom: str
    root_cause: str
    skill_required: str
    confidence: float
    suggested_technician_id: Optional[str]
    suggested_technician_name: Optional[str]
    reason: str


@dataclass(frozen=True)
class RecurrenceAssessment:
    engine_serial: str
    engine_model: str
    symptom: str
    technician_id: str
    technician_name: Optional[str]
    skill_required: str
    training_required: bool
    reason: str
    evidence: dict


def build_case_context(
    *,
    engine_serial: str,
    symptom: str,
    technician_id: Optional[str],
    engine_master: pd.DataFrame,
    technician_master: pd.DataFrame,
    engine_tests_raw: pd.DataFrame,
    recurrence_window_days: int = 60,
) -> str:
    """Create a compact, factual context string suitable for an LLM.

    This function does not call the LLM; it just summarizes known evidence:
    - engine/model
    - mapped root cause + skill
    - technician + prior interventions
    - recurrence evidence within a window
    """

    engine_model = _get_engine_model(engine_master, engine_serial) or "Unknown"
    rule = _rule_for(symptom, engine_model)

    root_cause = str(rule.get("root_cause", "Unknown"))
    skill_required = str(rule.get("skill_required", "Unknown"))
    confidence = float(rule.get("confidence", 0.5) or 0.5)

    tech_name = None
    if technician_id and technician_master is not None and not technician_master.empty:
        if "technician_id" in technician_master.columns:
            match = technician_master.loc[technician_master["technician_id"].astype(str) == str(technician_id)]
            if not match.empty and "technician_name" in match.columns:
                v = match.iloc[0]["technician_name"]
                tech_name = str(v) if pd.notna(v) else None

    intervention_count = 0
    last_intervention_date = None
    last_intervention_success = None
    recurrence_count = 0

    if engine_tests_raw is not None and not engine_tests_raw.empty:
        required = {"engine_serial", "symptom", "technician_id", "repair_success", "test_date"}
        if required.issubset(set(engine_tests_raw.columns)):
            hist = engine_tests_raw.copy()
            hist["engine_serial"] = hist["engine_serial"].astype(str)
            hist["symptom"] = hist["symptom"].astype(str)
            hist["technician_id"] = hist["technician_id"].astype(str)
            hist["repair_success"] = pd.to_numeric(hist["repair_success"], errors="coerce").fillna(0).astype(int)
            hist["_dt"] = hist["test_date"].apply(_safe_parse_date)

            case_hist = hist.loc[
                (hist["engine_serial"] == str(engine_serial))
                & (hist["symptom"] == str(symptom))
                & (hist["_dt"].notna())
            ].sort_values(by="_dt")

            if technician_id:
                tech_events = case_hist.loc[case_hist["technician_id"] == str(technician_id)]
                intervention_count = int(tech_events.shape[0])
                if not tech_events.empty:
                    last_event = tech_events.iloc[-1]
                    last_intervention_date = last_event["_dt"]
                    last_intervention_success = int(last_event["repair_success"])

                    later = case_hist.loc[case_hist["_dt"] > last_event["_dt"]]
                    if not later.empty:
                        recurrences = later.loc[(later["_dt"] - last_event["_dt"]).dt.days <= recurrence_window_days]
                        recurrence_count = int(recurrences.shape[0])

    lines = [
        "CASE FACTS:",
        f"- engine_serial: {engine_serial}",
        f"- engine_model: {engine_model}",
        f"- symptom: {symptom}",
        "",
        "RULE-BASED INFERENCE:",
        f"- likely_root_cause: {root_cause}",
        f"- skill_required: {skill_required}",
        f"- rule_confidence: {confidence:.2f}",
        "",
        "TECHNICIAN CONTEXT:",
        f"- technician_id: {technician_id or 'N/A'}",
        f"- technician_name: {tech_name or 'N/A'}",
        f"- interventions_on_same_engine_and_symptom: {intervention_count}",
        f"- last_intervention_success: {last_intervention_success if last_intervention_success is not None else 'N/A'}",
        f"- last_intervention_date: {last_intervention_date.isoformat() if last_intervention_date else 'N/A'}",
        f"- recurrences_within_{recurrence_window_days}_days_after_last_intervention: {recurrence_count}",
        "",
        "EXPLANATION REQUIREMENTS:",
        "- Explain what was observed.",
        "- Explain why the root cause/skill was inferred for this engine model.",
        "- If there is recurrence or failure, explain the detected pattern.",
        "- If training is recommended, explain why and what training (skill area) is needed.",
    ]

    return "\n".join(lines)


def _safe_parse_date(value: object) -> Optional[datetime]:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(str(value))
    except Exception:
        return None


def _get_engine_model(engine_master: pd.DataFrame, engine_serial: str) -> Optional[str]:
    if engine_master is None or engine_master.empty:
        return None
    if "engine_serial" not in engine_master.columns or "engine_model" not in engine_master.columns:
        return None

    match = engine_master.loc[engine_master["engine_serial"].astype(str) == str(engine_serial)]
    if match.empty:
        return None
    model = match.iloc[0]["engine_model"]
    return str(model) if pd.notna(model) else None


def _rule_for(symptom: str, engine_model: str) -> dict:
    rule = DIAGNOSTIC_RULES.get((symptom, engine_model))
    if not rule:
        return {"root_cause": "Unknown", "skill_required": "Unknown", "confidence": 0.5}
    return rule


def suggest_technician(
    *,
    engine_serial: str,
    symptom: str,
    engine_master: pd.DataFrame,
    technician_master: pd.DataFrame,
    engine_tests_raw: pd.DataFrame,
) -> TechnicianSuggestion:
    engine_model = _get_engine_model(engine_master, engine_serial) or "Unknown"
    rule = _rule_for(symptom, engine_model)

    root_cause = str(rule.get("root_cause", "Unknown"))
    skill_required = str(rule.get("skill_required", "Unknown"))
    confidence = float(rule.get("confidence", 0.5) or 0.5)

    if technician_master is None or technician_master.empty:
        return TechnicianSuggestion(
            engine_serial=engine_serial,
            engine_model=engine_model,
            symptom=symptom,
            root_cause=root_cause,
            skill_required=skill_required,
            confidence=confidence,
            suggested_technician_id=None,
            suggested_technician_name=None,
            reason="No technician roster available.",
        )

    tech = technician_master.copy()
    if "technician_id" not in tech.columns:
        return TechnicianSuggestion(
            engine_serial=engine_serial,
            engine_model=engine_model,
            symptom=symptom,
            root_cause=root_cause,
            skill_required=skill_required,
            confidence=confidence,
            suggested_technician_id=None,
            suggested_technician_name=None,
            reason="Technician roster is missing technician_id.",
        )

    tech["technician_id"] = tech["technician_id"].astype(str)
    if "technician_name" in tech.columns:
        tech["technician_name"] = tech["technician_name"].astype(str)
    else:
        tech["technician_name"] = "Unknown"

    if "primary_skill" in tech.columns:
        tech["primary_skill"] = tech["primary_skill"].astype(str)
    else:
        tech["primary_skill"] = "Unknown"

    perf = None
    if engine_tests_raw is not None and not engine_tests_raw.empty:
        required_cols = {"technician_id", "symptom", "engine_serial", "repair_success", "skill_used"}
        if required_cols.issubset(set(engine_tests_raw.columns)):
            tmp = engine_tests_raw.copy()
            tmp["technician_id"] = tmp["technician_id"].astype(str)
            tmp["skill_used"] = tmp["skill_used"].astype(str)

            perf = (
                tmp.groupby(["technician_id", "skill_used"], as_index=False)
                .agg(total_jobs=("repair_success", "count"), successful_repairs=("repair_success", "sum"))
            )
            perf["success_rate"] = (perf["successful_repairs"] / perf["total_jobs"]).fillna(0.0)

    candidates = tech.copy()
    candidates["skill_match"] = (candidates["primary_skill"] == skill_required).astype(int)

    if perf is not None:
        perf_skill = perf.loc[perf["skill_used"] == skill_required, ["technician_id", "success_rate", "total_jobs"]]
        candidates = candidates.merge(perf_skill, on="technician_id", how="left")
    else:
        candidates["success_rate"] = None
        candidates["total_jobs"] = None

    candidates["success_rate"] = candidates["success_rate"].fillna(-1.0)
    candidates["total_jobs"] = candidates["total_jobs"].fillna(0).astype(int)

    candidates = candidates.sort_values(
        by=["skill_match", "success_rate", "total_jobs", "experience_years" if "experience_years" in candidates.columns else "technician_id"],
        ascending=[False, False, False, False],
    )

    best = candidates.iloc[0]
    tech_id = str(best["technician_id"]) if pd.notna(best["technician_id"]) else None
    tech_name = str(best["technician_name"]) if pd.notna(best["technician_name"]) else None

    reason = (
        f"Issue '{symptom}' on engine {engine_serial} maps to skill '{skill_required}' for model '{engine_model}'. "
        f"Selected technician {tech_id} ({tech_name}) based on skill match={bool(best['skill_match'])} "
        f"and historical success_rate={float(best['success_rate']) if best['success_rate'] is not None else 'N/A'} "
        f"with total_jobs={int(best['total_jobs'])}."
    )

    return TechnicianSuggestion(
        engine_serial=engine_serial,
        engine_model=engine_model,
        symptom=symptom,
        root_cause=root_cause,
        skill_required=skill_required,
        confidence=confidence,
        suggested_technician_id=tech_id,
        suggested_technician_name=tech_name,
        reason=reason,
    )


def assess_recurrence_and_training(
    *,
    engine_serial: str,
    symptom: str,
    technician_id: str,
    engine_master: pd.DataFrame,
    technician_master: pd.DataFrame,
    engine_tests_raw: pd.DataFrame,
    recurrence_window_days: int = 60,
) -> RecurrenceAssessment:
    engine_model = _get_engine_model(engine_master, engine_serial) or "Unknown"
    rule = _rule_for(symptom, engine_model)
    skill_required = str(rule.get("skill_required", "Unknown"))

    tech_name = None
    if technician_master is not None and not technician_master.empty and "technician_id" in technician_master.columns:
        match = technician_master.loc[technician_master["technician_id"].astype(str) == str(technician_id)]
        if not match.empty and "technician_name" in match.columns:
            tech_name = str(match.iloc[0]["technician_name"]) if pd.notna(match.iloc[0]["technician_name"]) else None

    if engine_tests_raw is None or engine_tests_raw.empty:
        return RecurrenceAssessment(
            engine_serial=engine_serial,
            engine_model=engine_model,
            symptom=symptom,
            technician_id=str(technician_id),
            technician_name=tech_name,
            skill_required=skill_required,
            training_required=False,
            reason="No repair history available to assess recurrence.",
            evidence={"records": 0},
        )

    required = {"engine_serial", "symptom", "technician_id", "repair_success", "test_date"}
    if not required.issubset(set(engine_tests_raw.columns)):
        return RecurrenceAssessment(
            engine_serial=engine_serial,
            engine_model=engine_model,
            symptom=symptom,
            technician_id=str(technician_id),
            technician_name=tech_name,
            skill_required=skill_required,
            training_required=False,
            reason="Repair history is missing required columns for recurrence detection.",
            evidence={"missing_columns": sorted(list(required - set(engine_tests_raw.columns)))},
        )

    hist = engine_tests_raw.copy()
    hist["engine_serial"] = hist["engine_serial"].astype(str)
    hist["symptom"] = hist["symptom"].astype(str)
    hist["technician_id"] = hist["technician_id"].astype(str)
    hist["repair_success"] = pd.to_numeric(hist["repair_success"], errors="coerce").fillna(0).astype(int)
    hist["_dt"] = hist["test_date"].apply(_safe_parse_date)

    case_hist = hist.loc[
        (hist["engine_serial"] == str(engine_serial))
        & (hist["symptom"] == str(symptom))
    ].copy()

    case_hist = case_hist.loc[case_hist["_dt"].notna()].sort_values(by="_dt")

    tech_events = case_hist.loc[case_hist["technician_id"] == str(technician_id)].copy()
    if tech_events.empty:
        return RecurrenceAssessment(
            engine_serial=engine_serial,
            engine_model=engine_model,
            symptom=symptom,
            technician_id=str(technician_id),
            technician_name=tech_name,
            skill_required=skill_required,
            training_required=False,
            reason="No matching interventions found for this technician on this engine/symptom.",
            evidence={"records": int(case_hist.shape[0])},
        )

    last_event = tech_events.iloc[-1]
    last_dt = last_event["_dt"]
    last_success = int(last_event["repair_success"])

    cutoff = last_dt
    if cutoff is None:
        return RecurrenceAssessment(
            engine_serial=engine_serial,
            engine_model=engine_model,
            symptom=symptom,
            technician_id=str(technician_id),
            technician_name=tech_name,
            skill_required=skill_required,
            training_required=False,
            reason="Could not parse intervention date for recurrence analysis.",
            evidence={"last_event": last_event.to_dict()},
        )

    window_end = cutoff
    window_start = cutoff

    later = case_hist.loc[case_hist["_dt"] > cutoff].copy()
    if later.empty:
        training_required = (last_success == 0)
        if training_required:
            reason = EXPLANATION_TEMPLATES["training_explanation"].format(skill=skill_required)
        else:
            reason = "No recurrence observed after the technician's intervention."

        return RecurrenceAssessment(
            engine_serial=engine_serial,
            engine_model=engine_model,
            symptom=symptom,
            technician_id=str(technician_id),
            technician_name=tech_name,
            skill_required=skill_required,
            training_required=training_required,
            reason=reason,
            evidence={
                "last_intervention_success": last_success,
                "subsequent_occurrences": 0,
            },
        )

    recurrences = later.loc[
        (later["_dt"] - cutoff).dt.days <= recurrence_window_days
    ].copy()

    recurrence_count = int(recurrences.shape[0])

    training_required = (recurrence_count > 0) or (last_success == 0)

    if training_required:
        if recurrence_count > 0:
            reason = (
                f"The same issue '{symptom}' reoccurred {recurrence_count} time(s) within {recurrence_window_days} days "
                f"after technician {technician_id} intervention, indicating a skill gap in '{skill_required}'. "
                + EXPLANATION_TEMPLATES["training_explanation"].format(skill=skill_required)
            )
        else:
            reason = EXPLANATION_TEMPLATES["training_explanation"].format(skill=skill_required)
    else:
        reason = "No recurrence pattern detected and repair was successful."

    evidence = {
        "last_intervention_date": last_dt.isoformat() if last_dt else None,
        "last_intervention_success": last_success,
        "subsequent_occurrences_within_window": recurrence_count,
        "window_days": recurrence_window_days,
    }

    return RecurrenceAssessment(
        engine_serial=engine_serial,
        engine_model=engine_model,
        symptom=symptom,
        technician_id=str(technician_id),
        technician_name=tech_name,
        skill_required=skill_required,
        training_required=training_required,
        reason=reason,
        evidence=evidence,
    )
