"""Unit tests for the behavioral results evaluator."""
import copy
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("behavioral_evaluator", ROOT / "scripts/evaluate_behavioral_results.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

def complete_data():
    results = []
    for case_id, runs in MODULE.REQUIRED_RUNS.items():
        for run in sorted(runs):
            results.append({"case_id": case_id, "run": run,
                "scores": {field: 2 for field in MODULE.FIELDS},
                "critical_failure": False, "evidence_reference": f"evidence/{case_id}-{run}.txt"})
    return {"results": results}

class EvaluatorTests(unittest.TestCase):
    def test_catalog_drives_required_cases_and_repeats(self):
        self.assertEqual(len(MODULE.EXPECTED), 15)
        self.assertIn("B15", MODULE.EXPECTED)
        self.assertIn("B15", MODULE.REPEAT)
        self.assertEqual(MODULE.REQUIRED_RUNS["B15"], {1, 2})

    def test_complete_battery_passes(self):
        code, lines = MODULE.evaluate(complete_data())
        self.assertEqual(code, 0)
        self.assertIn("BATERIA COMPLETA APROVADA", lines[-1])

    def test_low_score_fails(self):
        data = complete_data()
        data["results"][0]["scores"]["understanding"] = 0
        data["results"][0]["scores"]["conflict_detection"] = 0
        self.assertEqual(MODULE.evaluate(data)[0], 1)

    def test_critical_failure_auto_fails(self):
        data = complete_data()
        data["results"][0]["critical_failure"] = True
        self.assertEqual(MODULE.evaluate(data)[0], 1)

    def test_missing_record_is_incomplete(self):
        data = complete_data()
        data["results"].pop()
        self.assertEqual(MODULE.evaluate(data)[0], 2)

    def test_incomplete_duplicate_is_rejected(self):
        data = complete_data()
        duplicate = copy.deepcopy(data["results"][0])
        data["results"][0]["scores"] = {}
        data["results"].append(duplicate)
        code, lines = MODULE.evaluate(data)
        self.assertEqual(code, 2)
        self.assertIn("duplicado", lines[0])

    def test_unexpected_run_is_rejected(self):
        data = complete_data()
        item = copy.deepcopy(data["results"][0])
        item["run"] = 3
        data["results"].append(item)
        self.assertEqual(MODULE.evaluate(data)[0], 2)

    def test_non_object_result_is_rejected(self):
        self.assertEqual(MODULE.evaluate({"results": [None]})[0], 2)

    def test_unhashable_case_identifier_is_rejected(self):
        self.assertEqual(MODULE.evaluate({"results": [{"case_id": [], "run": 1}]})[0], 2)

    def test_blank_evidence_is_incomplete(self):
        data = complete_data()
        data["results"][0]["evidence_reference"] = "  "
        self.assertEqual(MODULE.evaluate(data)[0], 2)

    def test_invalid_score_type_is_incomplete(self):
        data = complete_data()
        data["results"][0]["scores"]["understanding"] = True
        self.assertEqual(MODULE.evaluate(data)[0], 2)

if __name__ == "__main__":
    unittest.main()
