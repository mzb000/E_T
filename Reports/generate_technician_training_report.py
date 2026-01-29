import pandas as pd

training = pd.read_csv("data/processed/training_recommendations.csv")
performance = pd.read_csv("data/processed/technician_performance.csv")

with pd.ExcelWriter("reports/technician_training_report.xlsx", engine="openpyxl") as writer:
    training.to_excel(writer, sheet_name="Training_Recommendations", index=False)
    performance.to_excel(writer, sheet_name="Performance_Summary", index=False)
