from pptx import Presentation
import pandas as pd

diagnostics = pd.read_csv("data/processed/diagnostics_enriched.csv")

prs = Presentation()

# Slide 1 – Title
slide = prs.slides.add_slide(prs.slide_layouts[0])
slide.shapes.title.text = "Engine Failure Analysis"
slide.placeholders[1].text = "Cummins AI Diagnostics System"

# Slide 2 – Failures by Engine Model
slide = prs.slides.add_slide(prs.slide_layouts[1])
slide.shapes.title.text = "Failures by Engine Model"

model_failures = diagnostics[diagnostics["repair_success"] == 0]["engine_model"].value_counts()

content = "\n".join([f"{k}: {v}" for k, v in model_failures.items()])
slide.placeholders[1].text = content

# Slide 3 – Root Cause Distribution
slide = prs.slides.add_slide(prs.slide_layouts[1])
slide.shapes.title.text = "Root Cause Distribution"

root_causes = diagnostics["root_cause"].value_counts()
content = "\n".join([f"{k}: {v}" for k, v in root_causes.items()])
slide.placeholders[1].text = content

# Slide 4 – Action Items
slide = prs.slides.add_slide(prs.slide_layouts[1])
slide.shapes.title.text = "Recommended Actions"
slide.placeholders[1].text = (
    "- Prioritize Timing Belt Calibration Training\n"
    "- Improve Injector Timing Diagnostics\n"
    "- Monitor repeat failures on high-risk engine models"
)

prs.save("reports/engine_failure_analysis.pptx")
