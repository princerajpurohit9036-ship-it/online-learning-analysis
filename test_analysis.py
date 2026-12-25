import tempfile
import unittest
from pathlib import Path

from analyze_survey import analyze, create_sample_csv, load_and_clean_data, pearson_correlation


class TestOnlineLearningAnalysis(unittest.TestCase):
    def test_cleaning_filters_invalid_rows(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_file = Path(tmpdir) / "survey.csv"
            create_sample_csv(csv_file)
            records, skipped = load_and_clean_data(csv_file)
            self.assertEqual(len(records), 18)
            self.assertEqual(skipped, 2)

    def test_pearson_correlation_perfect_positive(self):
        self.assertEqual(pearson_correlation([1, 2, 3, 4], [2, 4, 6, 8]), 1.0)

    def test_analyze_summary_fields(self):
        sample = [
            {"student_id": "1", "platform": "Coursera", "preferred_format": "Video", "weekly_hours": 5.0, "satisfaction_score": 4.0, "completion_rate": 80.0},
            {"student_id": "2", "platform": "Udemy", "preferred_format": "Project", "weekly_hours": 10.0, "satisfaction_score": 5.0, "completion_rate": 90.0},
        ]
        result = analyze(sample)
        self.assertEqual(result["valid_responses"], 2)
        self.assertEqual(result["weekly_hours"]["mean"], 7.5)
        self.assertEqual(result["corr_hours_satisfaction"], 1.0)


if __name__ == "__main__":
    unittest.main()
