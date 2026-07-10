# PlacementPilot

PlacementPilot is a production-ready Flask web application for predicting student placement outcomes using machine learning. It combines a polished portfolio UI with authentication, SQLite-backed history, model comparison, PDF reports, and visual analytics.

## Features
- User registration and login
- Student dashboard and prediction history
- Model comparison between Random Forest and Logistic Regression
- Placement prediction with confidence and suggestions
- SQLite persistence for user accounts and predictions
- Admin dashboard for reviewing predictions
- Matplotlib charts for model accuracy and feature importance
- PDF report generation and download for each prediction
- Responsive dark-mode UI with loading animation

## Setup
1. Create and activate a virtual environment.
2. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Train the models:
   ```bash
   python train_model.py
   ```
4. Run the app:
   ```bash
   python app.py
   ```
5. Open http://127.0.0.1:5000

## Default Admin Account
- Email: admin@placementpilot.dev
- Password: Admin@12345

## Deployment
This app is ready for deployment on Render or similar platforms using Gunicorn:
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
