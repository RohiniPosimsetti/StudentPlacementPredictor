import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from train_model import create_sample_dataset, train_and_save_model


class TrainingTests(unittest.TestCase):
    def test_dataset_has_both_classes(self):
        df = create_sample_dataset()
        self.assertIn(0, df["Placement Status"].unique())
        self.assertIn(1, df["Placement Status"].unique())

    def test_model_artifacts_are_created(self):
        metadata = train_and_save_model()
        self.assertIn("best_model", metadata)
        self.assertIn("accuracy", metadata)


if __name__ == "__main__":
    unittest.main()
