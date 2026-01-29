# Cummins AI Diagnostics & Training Dashboard

## Overview
This project is an industrial AI system designed for Cummins engines to:
- Analyze engine diagnostic results
- Identify model-specific root causes
- Track technician performance
- Detect skill gaps
- Recommend targeted training
- Present insights via an interactive dashboard and management reports

The system is fully explainable and suitable for management decision-making.

---

## Key Features
- Engine model–specific diagnostics (e.g. Black Smoke analysis)
- Rule-based + AI-augmented reasoning
- Technician performance tracking
- Automated training recommendations
- Streamlit dashboard
- Management-ready PDF, Excel, and PPT reports
- Unit-tested AI logic

---

## Project Structure
Cummins Project/
│
├── data/
│ ├── raw/
│ ├── processed/
│ └── external/
│
├── src/
│ ├── config/
│ ├── data_pipeline/
│ ├── diagnostics/
│ ├── technician_analysis/
│ ├── ai_models/
│ ├── dashboard/
│ └── utils/
│
├── prompts/
├── reports/
├── tests/
├── requirements.txt
└── README.md


## To run the project
1. Install dependencies: pip install -r requirements.txt
2. Run the data pipeline: python src/data_pipeline/data_pipeline.py
3. Run the technician analysis: python src/technician_analysis/technician_analysis.py
4. Run the dashboard: python src/dashboard/dashboard.py


## To run the dashboard
.\.venv\Scripts\python.exe -m streamlit run Dashboard\app.py