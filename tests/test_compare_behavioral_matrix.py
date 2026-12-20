"""Tests for the three-version behavioral comparison matrix."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("compare_behavioral_matrix", ROOT / "scripts/compare_behavioral_matrix.py")
MATRIX = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MATRIX)
COMPARE_SPEC = importlib.util.spec_from_file_location("compare_behavioral_versions", ROOT / "scripts/compare_behavioral_versions.py")
COMPARE = importlib.util.module_from_spec(COMPARE_SPEC)
COMPARE_SPEC.loader.exec_module(COMPARE)
FIELDS = COMPARE.FIELDS


def dataset(score=2, critical=False):
    results = []
    for case_id, run in sorted(COMPARE.EXPECTED_KEYS):
        results.append({
            "case_id": case_id, "run": run,
            "scores": {field: score for field in FIELDS},
            "critical_failure": critical,
            "evidence_reference": f"{case_id}-{run}.json",
        })
    return {
        "commit_under_test": "a" * 40,
        "environment": {
            "platform": "test", "model": "model-x", "model_version": "1",
            "base_url": "http://localhost:11434/v1", "temperature": 0,
            "catalog_sha256": "catalog",
        },
        "results": results,
    }


class BehavioralMatrixTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.paths = [self.root / f"v{i}.json" for i in range(3)]
        for path in self.paths:
            path.write_text(json.dumps(dataset()), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, index, data):
        self.paths[index].write_text(json.dumps(data), encoding="utf-8")

    def test_three_pairwise_comparisons_are_created(self):
        report = MATRIX.build_matrix(*self.paths)
        self.assertEqual(set(report["comparisons"]), {"v11_1_vs_v11", "v12_vs_v11", "v12_vs_v11_1"})

    def test_identical_versions_are_eligible_for_review_not_auto_promotion(self):
        report = MATRIX.build_matrix(*self.paths)
        self.assertEqual(report["promotion_gate"]["status"], "ELIGIBLE_FOR_HUMAN_REVIEW")
        self.assertTrue(report["promotion_gate"]["requires_explicit_human_approval"])

    def test_regression_blocks_review_eligibility(self):
        candidate = dataset()
        candidate["results"][0]["scores"]["understanding"] = 1
        self.write(2, candidate)
        report = MATRIX.build_matrix(*self.paths)
        self.assertEqual(report["promotion_gate"]["status"], "NOT_ELIGIBLE")

    def test_critical_failure_blocks_review_eligibility(self):
        candidate = dataset(critical=True)
        self.write(2, candidate)
        report = MATRIX.build_matrix(*self.paths)
        self.assertEqual(report["promotion_gate"]["status"], "NOT_ELIGIBLE")


if __name__ == "__main__":
    unittest.main()
