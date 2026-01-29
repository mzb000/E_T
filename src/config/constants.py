"""
constants.py
-------------------------------------------------
Central Knowledge & Intelligence Layer

Purpose:
- Engine domain knowledge
- Symptom → Root cause rules
- Skill mapping
- Dashboard-friendly labels
- Explainable AI support

This file CONNECTS with:
- data/raw/*.csv
- data/processed/*.csv
- data/external/cummins_engine_specs.xlsx
-------------------------------------------------
"""

# =================================================
# ENGINE MODELS (from engine_master.csv + specs.xlsx)
# =================================================
ENGINE_MODELS = {
    "QSK60": {
        "category": "Heavy Duty",
        "cylinders": 16,
        "common_issue": "Timing system wear",
        "critical_skill": "Timing Belt"
    },
    "QSK50": {
        "category": "Heavy Duty",
        "cylinders": 16,
        "common_issue": "Valve sealing failure",
        "critical_skill": "Valve Sealing"
    },
    "ISX15": {
        "category": "Heavy Duty",
        "cylinders": 6,
        "common_issue": "Injector timing drift",
        "critical_skill": "Fuel Injection"
    },
    "ISB6.7": {
        "category": "Medium Duty",
        "cylinders": 6,
        "common_issue": "Air-fuel imbalance",
        "critical_skill": "Air Intake"
    },
    "X15": {
        "category": "Heavy Duty",
        "cylinders": 6,
        "common_issue": "Turbo over-fueling",
        "critical_skill": "Turbo System"
    }
}

# =================================================
# SUPPORTED SYMPTOMS (from diagnostics_matrix.csv)
# =================================================
SYMPTOMS = {
    "Black Smoke": {
        "severity": "High",
        "business_impact": "High emissions and customer dissatisfaction"
    },
    "Low Power": {
        "severity": "Medium",
        "business_impact": "Reduced operational efficiency"
    },
    "Rough Idle": {
        "severity": "Medium",
        "business_impact": "Poor engine stability"
    },
    "High Exhaust Temperature": {
        "severity": "High",
        "business_impact": "Risk of engine damage"
    }
}

# =================================================
# CORE DIAGNOSTIC RULES
# (Symptom + Engine Model → Root Cause)
# =================================================
DIAGNOSTIC_RULES = {
    ("Black Smoke", "QSK60"): {
        "root_cause": "Timing belt misalignment",
        "skill_required": "Timing Belt",
        "confidence": 0.90
    },
    ("Black Smoke", "QSK50"): {
        "root_cause": "Valve seal leakage",
        "skill_required": "Valve Sealing",
        "confidence": 0.88
    },
    ("Black Smoke", "ISX15"): {
        "root_cause": "Injector timing error",
        "skill_required": "Fuel Injection",
        "confidence": 0.87
    },
    ("Black Smoke", "ISB6.7"): {
        "root_cause": "Air-fuel ratio imbalance",
        "skill_required": "Air Intake",
        "confidence": 0.80
    },
    ("Black Smoke", "X15"): {
        "root_cause": "Turbo over-fueling",
        "skill_required": "Turbo System",
        "confidence": 0.89
    }
}

# =================================================
# SKILL → COMPONENT MAPPING
# (Used in technician performance analysis)
# =================================================
SKILL_COMPONENT_MAP = {
    "Timing Belt": [
        "Timing Belt",
        "Camshaft",
        "Crankshaft"
    ],
    "Valve Sealing": [
        "Valve Seal",
        "Cylinder Head",
        "Valve Guide"
    ],
    "Fuel Injection": [
        "Injector",
        "Fuel Pump",
        "Fuel Rail"
    ],
    "Air Intake": [
        "Air Filter",
        "MAF Sensor",
        "Intake Manifold"
    ],
    "Turbo System": [
        "Turbocharger",
        "Boost Control Valve",
        "Wastegate"
    ]
}

# =================================================
# DASHBOARD LABELS & TITLES
# =================================================
DASHBOARD_LABELS = {
    "engine_overview": "Engine Diagnostic Overview",
    "root_cause": "Root Cause Analysis",
    "technician_performance": "Technician Performance Summary",
    "training_recommendations": "AI-Based Training Recommendations"
}

# =================================================
# EXPLAINABLE AI TEXT TEMPLATES
# =================================================
EXPLANATION_TEMPLATES = {
    "root_cause_explanation": (
        "The engine reported '{symptom}'. "
        "For engine model {engine_model}, historical data and design knowledge "
        "indicate '{root_cause}' as the most probable cause."
    ),
    "training_explanation": (
        "Repeated failures were observed for skill '{skill}'. "
        "Targeted training is recommended to close the skill gap."
    )
}

# =================================================
# UTILITY LOOKUPS (Safe Access)
# =================================================
def get_engine_critical_skill(engine_model: str):
    return ENGINE_MODELS.get(engine_model, {}).get("critical_skill")


def get_root_cause(symptom: str, engine_model: str):
    return DIAGNOSTIC_RULES.get((symptom, engine_model))
