import json
import math
import pickle
import random
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Training pipeline for the placement prediction models.
BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "placement_dataset.csv"
MODEL_PATH = BASE_DIR / "model.pkl"
SCALER_PATH = BASE_DIR / "scaler.pkl"
METADATA_PATH = BASE_DIR / "model_info.json"

FEATURE_COLUMNS = [
    "CGPA",
    "Aptitude Score",
    "Communication Skills",
    "Technical Skills",
    "Internship",
    "Number of Projects",
    "Certifications",
    "Backlogs",
]
TARGET_COLUMN = "Placement Status"


def create_sample_dataset():
    """Create a synthetic placement dataset when no CSV file is present."""
    random.seed(42)
    rows = []
    for i in range(140):
        cgpa = round(random.uniform(5.5, 9.8), 2)
        aptitude = random.randint(45, 95)
        communication = random.randint(40, 95)
        technical = random.randint(45, 95)
        internship = random.choice([0, 1])
        projects = random.randint(0, 6)
        certifications = random.randint(0, 5)
        backlogs = random.randint(0, 3)

        score = (
            cgpa * 14
            + aptitude * 0.5
            + communication * 0.35
            + technical * 0.35
            + internship * 20
            + projects * 7
            + certifications * 5
            - backlogs * 8
        )

        placement_prob = 1 / (1 + math.exp(-(score - 240) / 40))
        placement_status = 1 if random.random() < placement_prob else 0

        rows.append(
            {
                "CGPA": cgpa,
                "Aptitude Score": aptitude,
                "Communication Skills": communication,
                "Technical Skills": technical,
                "Internship": "Yes" if internship == 1 else "No",
                "Number of Projects": projects,
                "Certifications": certifications,
                "Backlogs": backlogs,
                "Placement Status": placement_status,
            }
        )

    df = pd.DataFrame(rows)
    df.to_csv(DATASET_PATH, index=False)
    return df


def load_dataset():
    if not DATASET_PATH.exists():
        return create_sample_dataset()
    return pd.read_csv(DATASET_PATH)


def prepare_training_data():
    df = load_dataset()
    df = df.copy()
    df["Internship"] = df["Internship"].map({"Yes": 1, "No": 0})
    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]
    return X, y


def train_and_save_model():
    X, y = prepare_training_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    models = {
        "Random Forest": RandomForestClassifier(n_estimators=180, random_state=42),
        "Logistic Regression": LogisticRegression(max_iter=500, random_state=42),
    }

    results = {}
    for name, model in models.items():
        model.fit(X_train_scaled, y_train)
        predictions = model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, predictions)
        results[name] = round(float(accuracy), 4)

    best_model_name = max(results, key=results.get)
    best_model = models[best_model_name]
    best_model.fit(X_train_scaled, y_train)

    with MODEL_PATH.open("wb") as file:
        pickle.dump(best_model, file)
    with SCALER_PATH.open("wb") as file:
        pickle.dump(scaler, file)

    metadata = {
        "best_model": best_model_name,
        "accuracy": results,
        "feature_columns": FEATURE_COLUMNS,
    }
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def ensure_model_artifacts():
    if not MODEL_PATH.exists() or not SCALER_PATH.exists() or not METADATA_PATH.exists():
        return train_and_save_model()
    return get_model_metrics()


def get_model_metrics():
    if not METADATA_PATH.exists():
        return train_and_save_model()
    return json.loads(METADATA_PATH.read_text(encoding="utf-8"))


if __name__ == "__main__":
    train_and_save_model()
    print("Model trained and saved successfully.")
