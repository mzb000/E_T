import random
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "Data"
PROCESSED_DIR = PROJECT_ROOT / "Processed"


def _ensure_dirs() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def _make_fault_code(i: int) -> str:
    return f"F{i:04d}"


def _make_engine_serial(i: int) -> str:
    return f"ENG{i:04d}"


def _make_test_id(i: int) -> str:
    return f"TR{i:04d}"


def generate_diagnostics_matrix(
    *,
    engine_models: list[str],
    n_rows: int = 320,
    seed: int = 42,
) -> pd.DataFrame:
    random.seed(seed)

    symptoms = [
        ("Black Smoke", "High"),
        ("Low Power", "Medium"),
        ("Rough Idle", "Medium"),
        ("High Exhaust Temp", "High"),
        ("Poor Mileage", "Low"),
        ("Hard Start", "Medium"),
        ("Knocking Noise", "High"),
        ("High Oil Consumption", "High"),
        ("White Smoke", "High"),
        ("Blue Smoke", "High"),
    ]

    skill_catalog = {
        "Timing Belt": [
            "Timing belt misalignment",
            "Incorrect cam timing",
            "Crankshaft sensor offset",
            "Timing gear wear",
        ],
        "Valve Sealing": [
            "Valve seal leakage",
            "Valve compression loss",
            "Cylinder head gasket leak",
            "Valve guide wear",
        ],
        "Fuel Injection": [
            "Injector timing error",
            "Injector calibration issue",
            "Fuel rail pressure instability",
            "Fuel pump wear",
        ],
        "Air Intake": [
            "Air-fuel ratio imbalance",
            "Air intake restriction",
            "MAF sensor drift",
            "Boost leak in intake",
        ],
        "Turbo System": [
            "Turbo over-fueling",
            "Turbo efficiency loss",
            "Wastegate sticking",
            "Boost control valve failure",
        ],
    }

    rows = []
    for i in range(1, n_rows + 1):
        symptom, severity = random.choice(symptoms)
        engine_model = random.choice(engine_models)
        skill_area = random.choice(list(skill_catalog.keys()))
        root_cause = random.choice(skill_catalog[skill_area])

        rows.append(
            {
                "fault_code": _make_fault_code(i),
                "symptom": symptom,
                "engine_model": engine_model,
                "root_cause": root_cause,
                "skill_area": skill_area,
                "severity": severity,
            }
        )

    return pd.DataFrame(rows)


def generate_engine_master(*, engine_models: list[str], n_engines: int = 140, seed: int = 42) -> pd.DataFrame:
    random.seed(seed)

    horsepower_by_model = {
        "QSK60": 2000,
        "QSK50": 1800,
        "ISX15": 565,
        "ISB6.7": 300,
        "X15": 605,
    }

    rows = []
    for i in range(1, n_engines + 1):
        model = random.choice(engine_models)
        year = random.randint(2016, 2024)
        hp = horsepower_by_model.get(model, random.randint(250, 2000))
        rows.append(
            {
                "engine_serial": _make_engine_serial(i),
                "engine_model": model,
                "manufacture_year": year,
                "horsepower": hp,
            }
        )

    return pd.DataFrame(rows)


def generate_technician_master(*, n_techs: int = 35, seed: int = 42) -> pd.DataFrame:
    random.seed(seed)

    first_names = [
        "Ali",
        "Ahmed",
        "Umar",
        "Hassan",
        "Bilal",
        "Saad",
        "Zain",
        "Imran",
        "Fahad",
        "Hamza",
        "Adeel",
        "Shahid",
        "Owais",
        "Asad",
        "Usman",
    ]
    last_names = [
        "Khan",
        "Raza",
        "Farooq",
        "Ali",
        "Ahmed",
        "Noor",
        "Malik",
        "Shah",
        "Iqbal",
        "Javed",
        "Butt",
        "Siddiqui",
        "Qureshi",
        "Chaudhry",
        "Mirza",
    ]

    skills = ["Timing Belt", "Valve Sealing", "Fuel Injection", "Air Intake", "Turbo System"]

    rows = []
    for i in range(1, n_techs + 1):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        rows.append(
            {
                "technician_id": f"T{i:03d}",
                "technician_name": name,
                "experience_years": random.randint(1, 15),
                "primary_skill": random.choice(skills),
            }
        )

    return pd.DataFrame(rows)


def generate_engine_test_results_raw(
    *,
    engine_master: pd.DataFrame,
    diagnostics_matrix: pd.DataFrame,
    technician_master: pd.DataFrame,
    n_tests: int = 420,
    seed: int = 42,
) -> pd.DataFrame:
    random.seed(seed)

    start = date(2024, 1, 1)

    tech_ids = technician_master["technician_id"].tolist()
    tech_primary_skill = technician_master.set_index("technician_id")["primary_skill"].to_dict()

    rows = []
    for i in range(1, n_tests + 1):
        eng = engine_master.sample(1, random_state=seed + i).iloc[0]
        engine_serial = eng["engine_serial"]
        engine_model = eng["engine_model"]

        matrix_candidates = diagnostics_matrix[diagnostics_matrix["engine_model"] == engine_model]
        if matrix_candidates.empty:
            matrix_candidates = diagnostics_matrix

        rule = matrix_candidates.sample(1, random_state=seed + 10_000 + i).iloc[0]

        symptom = rule["symptom"]
        observed_issue = rule["root_cause"]
        skill_used = rule["skill_area"]

        technician_id = random.choice(tech_ids)

        # Bias: if technician primary skill matches the required skill, higher chance of success
        base_success = 0.78 if tech_primary_skill.get(technician_id) == skill_used else 0.55

        # Make Timing Belt a bit harder so we naturally get training recommendations
        if skill_used == "Timing Belt":
            base_success -= 0.18

        repair_success = 1 if random.random() < max(0.05, min(0.95, base_success)) else 0

        test_date = start + timedelta(days=random.randint(0, 240))

        rows.append(
            {
                "test_id": _make_test_id(i),
                "engine_serial": engine_serial,
                "engine_model": engine_model,
                "symptom": symptom,
                "observed_issue": observed_issue,
                "technician_id": technician_id,
                "skill_used": skill_used,
                "repair_success": repair_success,
                "test_date": test_date.isoformat(),
            }
        )

    return pd.DataFrame(rows)


def build_processed_outputs(
    *,
    engine_tests_raw: pd.DataFrame,
    diagnostics_matrix: pd.DataFrame,
    technician_master: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    # diagnostics_enriched.csv schema (matches current Processed file)
    severity_lookup = (
        diagnostics_matrix[["symptom", "engine_model", "severity"]]
        .drop_duplicates()
        .set_index(["symptom", "engine_model"])["severity"]
        .to_dict()
    )

    enriched = engine_tests_raw.copy()

    # The existing app expects these columns
    enriched["root_cause"] = enriched["observed_issue"]
    enriched["skill_required"] = enriched["skill_used"]
    enriched["severity"] = enriched.apply(
        lambda r: severity_lookup.get((r["symptom"], r["engine_model"]), "Medium"), axis=1
    )

    # confidence_score is consumed in the dashboard
    skill_conf = {
        "Timing Belt": 0.9,
        "Valve Sealing": 0.88,
        "Fuel Injection": 0.87,
        "Air Intake": 0.8,
        "Turbo System": 0.89,
    }
    enriched["confidence_score"] = enriched["skill_required"].map(skill_conf).fillna(0.5)

    diagnostics_enriched = enriched[
        [
            "test_id",
            "engine_serial",
            "engine_model",
            "symptom",
            "root_cause",
            "skill_required",
            "technician_id",
            "skill_used",
            "repair_success",
            "severity",
            "test_date",
        ]
    ].copy()

    # technician_performance.csv schema
    perf = (
        diagnostics_enriched.groupby(["technician_id", "skill_required"], as_index=False)
        .agg(
            total_jobs=("test_id", "count"),
            successful_repairs=("repair_success", "sum"),
        )
    )
    perf["failed_repairs"] = perf["total_jobs"] - perf["successful_repairs"]
    perf["success_rate"] = (perf["successful_repairs"] / perf["total_jobs"]).fillna(0.0).round(2)

    tech_name_lookup = technician_master.set_index("technician_id")["technician_name"].to_dict()
    tech_primary_lookup = technician_master.set_index("technician_id")["primary_skill"].to_dict()

    perf["technician_name"] = perf["technician_id"].map(tech_name_lookup).fillna("Unknown")
    perf["primary_skill"] = perf["technician_id"].map(tech_primary_lookup).fillna("Unknown")

    technician_performance = perf[
        [
            "technician_id",
            "technician_name",
            "primary_skill",
            "total_jobs",
            "successful_repairs",
            "failed_repairs",
            "success_rate",
        ]
    ].copy()

    # training_recommendations.csv schema
    # Rule: training required if enough samples and low success.
    # We want reasons to be realistic and include the phrasing used in tests ("Repeated failures").
    merged = technician_performance.merge(
        perf[["technician_id", "skill_required", "total_jobs", "failed_repairs", "success_rate"]],
        on="technician_id",
        how="left",
    )

    rows = []
    for _, row in merged.iterrows():
        total_jobs = int(row.get("total_jobs", 0) or 0)
        failed_repairs = int(row.get("failed_repairs", 0) or 0)
        success_rate = float(row.get("success_rate", 0.0) or 0.0)
        skill_area = row.get("skill_required") or row.get("primary_skill")

        training_required = bool(total_jobs >= 4 and success_rate < 0.6) or bool(failed_repairs >= 3)
        if training_required:
            reason = f"Repeated failures were observed for skill '{skill_area}'. Targeted training is recommended."
        else:
            reason = "Performance within acceptable limits"

        rows.append(
            {
                "technician_id": row["technician_id"],
                "technician_name": row["technician_name"],
                "skill_area": skill_area,
                "training_required": "YES" if training_required else "NO",
                "reason": reason,
            }
        )

    training_recommendations = pd.DataFrame(rows)

    return diagnostics_enriched, technician_performance, training_recommendations


def main() -> None:
    _ensure_dirs()

    engine_models = ["QSK60", "QSK50", "ISX15", "ISB6.7", "X15"]

    diagnostics_matrix = generate_diagnostics_matrix(engine_models=engine_models, n_rows=320)
    engine_master = generate_engine_master(engine_models=engine_models, n_engines=140)
    technician_master = generate_technician_master(n_techs=35)
    engine_test_results_raw = generate_engine_test_results_raw(
        engine_master=engine_master,
        diagnostics_matrix=diagnostics_matrix,
        technician_master=technician_master,
        n_tests=420,
    )

    diagnostics_enriched, technician_performance, training_recommendations = build_processed_outputs(
        engine_tests_raw=engine_test_results_raw,
        diagnostics_matrix=diagnostics_matrix,
        technician_master=technician_master,
    )

    diagnostics_matrix.to_csv(DATA_DIR / "diagnostics_matrix.csv", index=False)
    engine_master.to_csv(DATA_DIR / "engine_master.csv", index=False)
    technician_master.to_csv(DATA_DIR / "technician_master.csv", index=False)
    engine_test_results_raw.to_csv(DATA_DIR / "engine_test_results_raw.csv", index=False)

    diagnostics_enriched.to_csv(PROCESSED_DIR / "diagnostics_enriched.csv", index=False)
    technician_performance.to_csv(PROCESSED_DIR / "technician_performance.csv", index=False)
    training_recommendations.to_csv(PROCESSED_DIR / "training_recommendations.csv", index=False)

    print("Generated datasets:")
    print(f"- {DATA_DIR / 'diagnostics_matrix.csv'} ({len(diagnostics_matrix)} rows)")
    print(f"- {DATA_DIR / 'engine_master.csv'} ({len(engine_master)} rows)")
    print(f"- {DATA_DIR / 'technician_master.csv'} ({len(technician_master)} rows)")
    print(f"- {DATA_DIR / 'engine_test_results_raw.csv'} ({len(engine_test_results_raw)} rows)")
    print("Generated processed outputs:")
    print(f"- {PROCESSED_DIR / 'diagnostics_enriched.csv'} ({len(diagnostics_enriched)} rows)")
    print(f"- {PROCESSED_DIR / 'technician_performance.csv'} ({len(technician_performance)} rows)")
    print(f"- {PROCESSED_DIR / 'training_recommendations.csv'} ({len(training_recommendations)} rows)")


if __name__ == "__main__":
    main()
