from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import pandas as pd

diagnostics = pd.read_csv("data/processed/diagnostics_enriched.csv")
training = pd.read_csv("data/processed/training_recommendations.csv")

doc = SimpleDocTemplate("reports/management_summary.pdf")
styles = getSampleStyleSheet()
story = []

total_engines = diagnostics["engine_serial"].nunique()
issues = diagnostics[diagnostics["repair_success"] == 0].shape[0]
black_smoke = diagnostics[diagnostics["symptom"] == "Black Smoke"].shape[0]
success_rate = diagnostics["repair_success"].mean() * 100
training_needed = training[training["training_required"] == "YES"].shape[0]

story.append(Paragraph("<b>Cummins AI Diagnostic – Management Summary</b>", styles["Title"]))
story.append(Paragraph(f"Total Engines Tested: {total_engines}", styles["Normal"]))
story.append(Paragraph(f"Detected Issues: {issues}", styles["Normal"]))
story.append(Paragraph(f"Black Smoke Cases: {black_smoke}", styles["Normal"]))
story.append(Paragraph(f"Overall Success Rate: {success_rate:.0f}%", styles["Normal"]))
story.append(Paragraph(f"Technicians Requiring Training: {training_needed}", styles["Normal"]))

doc.build(story)
