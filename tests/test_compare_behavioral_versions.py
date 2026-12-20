"""Tests for behavioral version regression comparison."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("compare_behavioral_versions", ROOT / "scripts/compare_behavioral_versions.py")
COMPARE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(COMPARE)
FIELDS = COMPARE.FIELDS


def make_results(score=2, critical=False):
    results = []
    for case_id, run in sorted(COMPARE.EXPECTED_KEYS):
        results.append({
            "case_id": case_id, "run": run,
            "scores": {field: score for field in FIELDS},
            "critical_failure": critical,
            "evidence_reference": f"{case_id}-run{run}.json",
        })
    return {
        "commit_under_test": "a" * 40,
        "environment": {"model": "test-model", "platform": "test"},
        "results": results,
    }


class BehavioralVersionComparisonTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.baseline = self.root / "baseline.json"
        self.candidate = self.root / "candidate.json"
        self.write(self.baseline, make_results())
        self.write(self.candidate, make_results())

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, path, data):
        path.write_text(json.dumps(data), encoding="utf-8")

    def test_rejects_different_model_or_execution_conditions(self):
        data = make_results()
        data["environment"]["model"] = "different-model"
        self.write(self.candidate, data)
        with self.assertRaisesRegex(ValueError, "Ambiente não comparável"):
            COMPARE.compare(self.baseline, self.candidate)

    def test_allows_prompt_hash_to_differ_as_test_variable(self):
        baseline = make_results()
        candidate = make_results()
        baseline["environment"]["prompt_sha256"] = "old-prompt"
        candidate["environment"]["prompt_sha256"] = "new-prompt"
        self.write(self.baseline, baseline)
        self.write(self.candidate, candidate)
        self.assertEqual(COMPARE.compare(self.baseline, self.candidate)["status"], "NO_CHANGE")

    def test_identical_versions_no_change(self):
        self.assertEqual(COMPARE.compare(self.baseline, self.candidate)["status"], "NO_CHANGE")

    def test_candidate_improved(self):
        data = make_results()
        data["results"][0]["scores"]["understanding"] = 1
        self.write(self.baseline, data)
        self.write(self.candidate, make_results())
        self.assertEqual(COMPARE.compare(self.baseline, self.candidate)["status"], "IMPROVED")

    def test_dimension_drop_is_regression_even_if_total_holds(self):
        data = make_results()
        data["results"][0]["scores"]["understanding"] = 1
        self.write(self.candidate, data)
        report = COMPARE.compare(self.baseline, self.candidate)
        self.assertEqual(report["status"], "REGRESSION")
        self.assertTrue(report["regressions"])

    def test_new_critical_failure_is_regression(self):
        data = make_results()
        data["results"][0]["critical_failure"] = True
        self.write(self.candidate, data)
        self.assertEqual(COMPARE.compare(self.baseline, self.candidate)["status"], "REGRESSION")

    def test_resolved_critical_failure_is_improvement(self):
        data = make_results(critical=True)
        self.write(self.baseline, data)
        self.write(self.candidate, make_results())
        self.assertEqual(COMPARE.compare(self.baseline, self.candidate)["status"], "IMPROVED")

    def test_incomplete_baseline_rejected(self):
        data = make_results()
        data["results"].pop()
        self.write(self.baseline, data)
        with self.assertRaisesRegex(ValueError, "bateria incompleta"):
            COMPARE.compare(self.baseline, self.candidate)

    def test_duplicate_run_rejected(self):
        data = make_results()
        data["results"].append(dict(data["results"][0]))
        self.write(self.candidate, data)
        with self.assertRaisesRegex(ValueError, "duplicado"):
            COMPARE.compare(self.baseline, self.candidate)

    def test_invalid_score_rejected(self):
        data = make_results()
        data["results"][0]["scores"]["understanding"] = 3
        self.write(self.candidate, data)
        with self.assertRaisesRegex(ValueError, "pontuação incompleta"):
            COMPARE.compare(self.baseline, self.candidate)

    def test_missing_critical_flag_rejected(self):
        data = make_results()
        data["results"][0]["critical_failure"] = None
        self.write(self.candidate, data)
        with self.assertRaisesRegex(ValueError, "critical_failure"):
            COMPARE.compare(self.baseline, self.candidate)

    def test_dimension_means_reported(self):
        report = COMPARE.compare(self.baseline, self.candidate)
        self.assertEqual(report["dimensions"]["understanding"]["delta"], 0.0)
        self.assertEqual(report["coverage"]["expected_runs"], 22)


if __name__ == "__main__":
    unittest.main()
