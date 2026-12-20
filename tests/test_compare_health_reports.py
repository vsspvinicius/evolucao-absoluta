"""Regression tests for structured project-health comparison."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("compare_health_reports", ROOT / "scripts/compare_health_reports.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class HealthReportComparisonTests(unittest.TestCase):
    def setUp(self):
        self.baseline = {
            "version": "12.12.2", "repository_health": "REVIEW_REQUIRED",
            "errors": [], "warnings": ["README warning"],
            "unmapped_test_files": ["tests/test_old.py"],
            "capabilities_without_behavioral_case_mapping": ["cap-old"],
            "ci_evidence": {"commit_sha": "old"}
        }

    def test_detects_new_regressions_and_preserves_improvements(self):
        current = {
            "version": "12.12.3", "repository_health": "BLOCKED",
            "errors": ["new structural error"], "warnings": ["README warning", "new warning"],
            "unmapped_test_files": ["tests/test_new.py"],
            "capabilities_without_behavioral_case_mapping": [],
            "ci_evidence": {"commit_sha": "new"}
        }
        result = MODULE.compare_reports(self.baseline, current)
        self.assertEqual(result["status"], "REGRESSION_DETECTED")
        self.assertGreaterEqual(result["regression_count"], 4)
        self.assertTrue(any(x["item"] == "cap-old" for x in result["improvements"]))
        self.assertEqual(result["current_commit"], "new")

    def test_no_new_regressions_does_not_claim_validation(self):
        current = dict(self.baseline)
        result = MODULE.compare_reports(self.baseline, current)
        self.assertEqual(result["status"], "NO_NEW_REGRESSIONS_DETECTED")
        self.assertTrue(result["limitations"])

    def test_rejects_malformed_list_fields(self):
        current = dict(self.baseline)
        current["errors"] = "not-a-list"
        with self.assertRaises(ValueError):
            MODULE.compare_reports(self.baseline, current)


if __name__ == "__main__":
    unittest.main()
