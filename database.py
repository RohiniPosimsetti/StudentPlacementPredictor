import os
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "placement_app.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student'
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            student_name TEXT NOT NULL,
            cgpa REAL NOT NULL,
            aptitude_score INTEGER NOT NULL,
            communication_skills INTEGER NOT NULL,
            technical_skills INTEGER NOT NULL,
            internship TEXT NOT NULL,
            number_of_projects INTEGER NOT NULL,
            certifications INTEGER NOT NULL,
            backlogs INTEGER NOT NULL,
            placement_probability REAL NOT NULL,
            selected INTEGER NOT NULL,
            confidence_score REAL NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """
    )
    conn.commit()
    conn.close()


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_user(username, email, password, role="student"):
    password_hash = generate_password_hash(password)
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
        (username, email, password_hash, role),
    )
    conn.commit()
    conn.close()


def ensure_admin_user():
    if get_user_by_email("admin@placementpilot.dev") is None:
        create_user("admin", "admin@placementpilot.dev", "Admin@12345", role="admin")


def get_user_by_email(email):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return user


def verify_user(email, password):
    user = get_user_by_email(email)
    if user and check_password_hash(user["password_hash"], password):
        return user
    return None


def save_prediction(user_id, payload, result):
    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO predictions (
            user_id, student_name, cgpa, aptitude_score, communication_skills,
            technical_skills, internship, number_of_projects, certifications,
            backlogs, placement_probability, selected, confidence_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            payload["student_name"],
            payload["cgpa"],
            payload["aptitude_score"],
            payload["communication_skills"],
            payload["technical_skills"],
            payload["internship"],
            payload["number_of_projects"],
            payload["certifications"],
            payload["backlogs"],
            result["placement_probability"],
            1 if result["selected"] else 0,
            result["confidence_score"],
        ),
    )
    conn.commit()
    conn.close()


def get_prediction_history(user_id):
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT * FROM predictions WHERE user_id = ? ORDER BY id DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    return rows


def get_all_predictions():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM predictions ORDER BY id DESC").fetchall()
    conn.close()
    return rows


def validate_registration_payload(username, email, password, confirm_password):
    if not username or len(username) < 3:
        return "Username must be at least 3 characters long."
    if "@" not in email or "." not in email:
        return "Please enter a valid email address."
    if password != confirm_password:
        return "Passwords do not match."
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    return None


def validate_prediction_payload(payload):
    if not payload.get("student_name", "").strip():
        return "Student name is required."
    if not 0 <= float(payload.get("cgpa", 0)) <= 10:
        return "CGPA must be between 0 and 10."
    if not 0 <= float(payload.get("aptitude_score", 0)) <= 100:
        return "Aptitude score must be between 0 and 100."
    if not 0 <= float(payload.get("communication_skills", 0)) <= 100:
        return "Communication skills must be between 0 and 100."
    if not 0 <= float(payload.get("technical_skills", 0)) <= 100:
        return "Technical skills must be between 0 and 100."
    if payload.get("internship") not in {"Yes", "No"}:
        return "Please select whether the student completed an internship."
    if int(payload.get("number_of_projects", 0)) < 0:
        return "Number of projects cannot be negative."
    if int(payload.get("certifications", 0)) < 0:
        return "Certifications cannot be negative."
    if int(payload.get("backlogs", 0)) < 0:
        return "Backlogs cannot be negative."
    return None
