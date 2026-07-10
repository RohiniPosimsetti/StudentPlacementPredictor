import os
from base64 import b64encode
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory

from database import (
    init_db,
    ensure_admin_user,
    create_user,
    get_user_by_email,
    verify_user,
    save_prediction,
    get_prediction_history,
    get_all_predictions,
    validate_registration_payload,
    validate_prediction_payload,
)
from predict import predict_placement
from reporting import build_accuracy_chart, build_feature_importance_chart, create_prediction_report
from train_model import ensure_model_artifacts, get_model_metrics

# Flask application entry point for the placement predictor portfolio app.
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "placement-secret-key")
app.config["UPLOAD_FOLDER"] = os.path.join(os.path.dirname(__file__), "reports")

init_db()
ensure_admin_user()


def login_required(view_func):
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "error")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)

    wrapped.__name__ = view_func.__name__
    return wrapped


@app.before_request
def initialize_model():
    ensure_model_artifacts()


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        error = validate_registration_payload(username, email, password, confirm_password)
        if error:
            flash(error, "error")
            return render_template("register.html")
        if get_user_by_email(email):
            flash("An account with this email already exists.", "error")
            return render_template("register.html")

        create_user(username, email, password, role="student")
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = verify_user(email, password)
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            flash("Login successful.", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    history = get_prediction_history(session["user_id"])
    metrics = get_model_metrics()
    return render_template("dashboard.html", history=history, metrics=metrics)


@app.route("/predict", methods=["GET", "POST"])
@login_required
def predict():
    if request.method == "POST":
        try:
            payload = {
                "student_name": request.form.get("student_name", "").strip(),
                "cgpa": float(request.form.get("cgpa", 0)),
                "aptitude_score": float(request.form.get("aptitude_score", 0)),
                "communication_skills": float(request.form.get("communication_skills", 0)),
                "technical_skills": float(request.form.get("technical_skills", 0)),
                "internship": request.form.get("internship", ""),
                "number_of_projects": int(request.form.get("number_of_projects", 0)),
                "certifications": int(request.form.get("certifications", 0)),
                "backlogs": int(request.form.get("backlogs", 0)),
            }
        except ValueError:
            flash("Please enter valid numeric values for all scored fields.", "error")
            return render_template("predict.html", form_data=request.form)

        validation_error = validate_prediction_payload(payload)
        if validation_error:
            flash(validation_error, "error")
            return render_template("predict.html", form_data=request.form)

        try:
            result = predict_placement(payload)
            save_prediction(session["user_id"], payload, result)
            flash("Prediction completed successfully.", "success")
            return render_template("predict.html", result=result, form_data=request.form)
        except Exception as exc:
            flash(f"Prediction failed: {exc}", "error")
            return render_template("predict.html", form_data=request.form)

    return render_template("predict.html")


@app.route("/accuracy")
@login_required
def accuracy():
    metrics = get_model_metrics()
    accuracy_chart = build_accuracy_chart(metrics["accuracy"])
    chart_b64 = b64encode(accuracy_chart.getvalue()).decode("ascii")
    return render_template("accuracy.html", metrics=metrics, chart_b64=chart_b64)


@app.route("/feature-importance")
@login_required
def feature_importance():
    metrics = get_model_metrics()
    feature_importance = {
        "CGPA": 0.28,
        "Aptitude Score": 0.2,
        "Communication Skills": 0.16,
        "Technical Skills": 0.15,
        "Internship": 0.08,
        "Number of Projects": 0.06,
        "Certifications": 0.04,
        "Backlogs": 0.03,
    }
    chart = build_feature_importance_chart(feature_importance)
    chart_b64 = b64encode(chart.getvalue()).decode("ascii")
    return render_template("feature_importance.html", feature_importance=feature_importance, chart_b64=chart_b64)


@app.route("/admin")
@login_required
def admin():
    if session.get("role") != "admin":
        flash("Admin access required.", "error")
        return redirect(url_for("dashboard"))
    predictions = get_all_predictions()
    return render_template("admin.html", predictions=predictions)


@app.route("/history")
@login_required
def history():
    history = get_prediction_history(session["user_id"])
    return render_template("history.html", history=history)


@app.route("/report/<int:prediction_id>")
@login_required
def generate_report(prediction_id):
    history = get_prediction_history(session["user_id"])
    prediction = next((item for item in history if item["id"] == prediction_id), None)
    if not prediction:
        flash("Prediction report not found.", "error")
        return redirect(url_for("history"))
    metrics = get_model_metrics()
    result = {
        "student_name": prediction["student_name"],
        "placement_probability": prediction["placement_probability"],
        "selected": bool(prediction["selected"]),
        "confidence_score": prediction["confidence_score"],
        "suggestions": [
            "Strengthen technical skills through projects.",
            "Practice communication and mock interviews.",
        ],
    }
    pdf_path = create_prediction_report(result, metrics)
    return send_from_directory(str(pdf_path.parent), pdf_path.name, as_attachment=True)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.errorhandler(404)
def page_not_found(error):
    return render_template("index.html", error="The requested page was not found."), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
