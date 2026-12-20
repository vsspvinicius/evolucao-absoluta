"""Tests for the aggregated repository health report."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("audit_project_health", ROOT / "scripts/audit_project_health.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ProjectHealthTests(unittest.TestCase):
    def test_report_keeps_validation_layers_distinct(self):
        report = MODULE.build_report(ROOT, ci_env={})
        self.assertIn(report["repository_health"], {"CLEAN", "REVIEW_REQUIRED", "BLOCKED"})
        self.assertTrue(report["limitations"])
        self.assertEqual(report["version"], "12.5.0")
        self.assertIsNone(report["ci_evidence"]["run_id"])

    def test_ci_metadata_is_not_misrepresented_as_behavioral_validation(self):
        report = MODULE.build_report(ROOT, ci_env={
            "GITHUB_RUN_ID": "123", "GITHUB_RUN_ATTEMPT": "1",
            "GITHUB_SHA": "abc", "GITHUB_WORKFLOW": "Repository checks"
        })
        self.assertEqual(report["ci_evidence"]["capture_point"], "after_unit_test_step_in_validate_workflow")
        self.assertIn("não valida comportamento do agente", report["ci_evidence"]["interpretation"])

    def test_unmapped_tests_are_reported_not_blocked(self):
        report = MODULE.build_report(ROOT, ci_env={})
        self.assertEqual(report["summary"]["unmapped_test_files"], len(report["unmapped_test_files"]))
        self.assertIsInstance(report["unmapped_test_files"], list)


if __name__ == "__main__":
    unittest.main()
