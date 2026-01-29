"""
deepseek_inference.py
------------------------------------------------
Handles interaction with DeepSeek LLM
------------------------------------------------
"""

from src.ai_models.deepseek_prompt_templates import (
    DIAGNOSTICS_PROMPT,
    TRAINING_RECOMMENDATION_PROMPT
)
from src.ai_models.model_utils import safe_json_parse, clamp_confidence


class DeepSeekInference:
    """
    Wrapper class for DeepSeek LLM
    """

    def __init__(self, llm_client):
        """
        llm_client:
        Any DeepSeek-compatible client
        (kept abstract on purpose)
        """
        self.client = llm_client

    def diagnose_engine(
        self,
        engine_model,
        engine_serial,
        symptom,
        engine_knowledge,
        diagnostic_history
    ):
        prompt = DIAGNOSTICS_PROMPT.format(
            engine_model=engine_model,
            engine_serial=engine_serial,
            symptom=symptom,
            engine_knowledge=engine_knowledge,
            diagnostic_history=diagnostic_history
        )

        response = self.client.generate(prompt)
        parsed = safe_json_parse(response)

        if "confidence" in parsed:
            parsed["confidence"] = clamp_confidence(parsed["confidence"])

        return parsed

    def recommend_training(
        self,
        technician_name,
        skill_area,
        total_jobs,
        success_rate,
        failure_rate,
        failure_pattern
    ):
        prompt = TRAINING_RECOMMENDATION_PROMPT.format(
            technician_name=technician_name,
            skill_area=skill_area,
            total_jobs=total_jobs,
            success_rate=success_rate,
            failure_rate=failure_rate,
            failure_pattern=failure_pattern
        )

        response = self.client.generate(prompt)
        return safe_json_parse(response)
