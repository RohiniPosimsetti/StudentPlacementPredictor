import json
import pickle
from pathlib import Path

import numpy as np

# Prediction helpers for loading saved model artifacts and scoring new input.

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model.pkl"
SCALER_PATH = BASE_DIR / "scaler.pkl"
METADATA_PATH = BASE_DIR / "model_info.json"


def load_artifacts():
    with MODEL_PATH.open("rb") as model_file:
        model = pickle.load(model_file)
    with SCALER_PATH.open("rb") as scaler_file:
        scaler = pickle.load(scaler_file)
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    return model, scaler, metadata


def build_feature_vector(payload):
    features = [
        payload["cgpa"],
        payload["aptitude_score"],
        payload["communication_skills"],
        payload["technical_skills"],
        1 if payload["internship"] == "Yes" else 0,
        payload["number_of_projects"],
        payload["certifications"],
        payload["backlogs"],
    ]
    return np.array(features).reshape(1, -1)


def generate_suggestions(payload, probability):
    suggestions = []
    if payload["cgpa"] < 8.0:
        suggestions.append("Strengthen your CGPA by focusing on core subjects and revision planning.")
    if payload["aptitude_score"] < 70:
        suggestions.append("Practice aptitude and reasoning questions daily to improve your exam performance.")
    if payload["communication_skills"] < 70:
        suggestions.append("Work on communication by joining public speaking clubs or mock interviews.")
    if payload["technical_skills"] < 70:
        suggestions.append("Build hands-on projects and sharpen your technical stack to stand out.")
    if payload["internship"] != "Yes":
        suggestions.append("Try to secure an internship to strengthen your profile during campus placements.")
    if payload["number_of_projects"] < 2:
        suggestions.append("Create at least two portfolio-worthy projects to showcase practical skills.")
    if payload["certifications"] < 1:
        suggestions.append("Earn a relevant certification to validate your expertise in modern tools.")
    if payload["backlogs"] > 0:
        suggestions.append("Clear backlogs early so they do not impact your placement eligibility.")

    if not suggestions:
        suggestions.append("Your profile is already strong. Keep refining your skills and continue networking.")

    return suggestions[:4]


def predict_placement(payload):
    """Return placement probability, decision, confidence, and suggestions."""
    model, scaler, metadata = load_artifacts()
    feature_vector = build_feature_vector(payload)
    scaled_features = scaler.transform(feature_vector)
    probability = float(model.predict_proba(scaled_features)[0][1])
    selected = probability >= 0.5

    return {
        "student_name": payload.get("student_name", "Student"),
        "placement_probability": round(probability * 100, 2),
        "selected": selected,
        "confidence_score": round(max(probability, 1 - probability) * 100, 2),
        "suggestions": generate_suggestions(payload, probability),
        "best_model": metadata.get("best_model", "Random Forest"),
        "accuracy": metadata.get("accuracy", {}),
    }
