import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from fpdf import FPDF

BASE_DIR = Path(__file__).resolve().parent
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(exist_ok=True)


def build_accuracy_chart(accuracy_data):
    labels = list(accuracy_data.keys())
    values = [accuracy_data[name] * 100 for name in labels]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(labels, values, color=["#4f7cff", "#22c55e"])
    ax.set_ylabel("Accuracy (%)")
    ax.set_title("Model Accuracy Comparison")
    ax.set_ylim(0, 100)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf


def build_feature_importance_chart(feature_importance):
    labels = list(feature_importance.keys())
    values = list(feature_importance.values())
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.barh(labels, values, color="#4f7cff")
    ax.set_xlabel("Importance")
    ax.set_title("Feature Importance")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf


def create_prediction_report(result, metrics):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Student Placement Prediction Report", ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Arial", size=11)
    pdf.cell(0, 8, f"Student: {result['student_name']}", ln=True)
    pdf.cell(0, 8, f"Placement Chance: {result['placement_probability']}%", ln=True)
    pdf.cell(0, 8, f"Decision: {'Selected' if result['selected'] else 'Not Selected'}", ln=True)
    pdf.cell(0, 8, f"Confidence Score: {result['confidence_score']}%", ln=True)
    pdf.ln(3)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Suggestions", ln=True)
    pdf.set_font("Arial", size=10)
    for suggestion in result.get("suggestions", []):
        pdf.multi_cell(0, 6, f"- {suggestion}")
    pdf.ln(3)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Model Accuracy", ln=True)
    pdf.set_font("Arial", size=10)
    for name, value in metrics.get("accuracy", {}).items():
        pdf.cell(0, 6, f"- {name}: {value * 100:.2f}%", ln=True)
    output_path = REPORTS_DIR / f"{result['student_name'].replace(' ', '_')}_report.pdf"
    pdf.output(str(output_path))
    return output_path
