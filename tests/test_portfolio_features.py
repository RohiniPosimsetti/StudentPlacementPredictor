import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from database import validate_prediction_payload, validate_registration_payload


class PortfolioFeatureTests(unittest.TestCase):
    def test_registration_validation_rejects_weak_password(self):
        error = validate_registration_payload("Ada", "ada@example.com", "weak", "weak")
        self.assertIn("Password must", error)

    def test_prediction_validation_rejects_invalid_scores(self):
        payload = {
            "student_name": "Ava",
            "cgpa": 11,
            "aptitude_score": 90,
            "communication_skills": 80,
            "technical_skills": 75,
            "internship": "Yes",
            "number_of_projects": 2,
            "certifications": 1,
            "backlogs": 0,
        }
        error = validate_prediction_payload(payload)
        self.assertIn("CGPA", error)


if __name__ == "__main__":
    unittest.main()
