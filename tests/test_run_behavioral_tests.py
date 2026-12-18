"""Unit tests for the behavioral runner; no network calls are made."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("behavioral_runner", ROOT / "scripts/run_behavioral_tests.py")
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.catalog = {"cases": [
            {"id": "B01", "input": "conflict", "expected": "private criteria", "critical_repeat": True},
            {"id": "B02", "input": "simple", "expected": "private criteria", "critical_repeat": False},
        ]}

    def test_plans_repeated_critical_case(self):
        self.assertEqual([(c["id"], n) for c, n in RUNNER.planned_runs(self.catalog)],
                         [("B01", 1), ("B01", 2), ("B02", 1)])

    def test_selects_requested_case(self):
        planned = RUNNER.planned_runs(self.catalog, ["B02"])
        self.assertEqual([(c["id"], n) for c, n in planned], [("B02", 1)])

    def test_rejects_unknown_case(self):
        with self.assertRaises(ValueError):
            RUNNER.planned_runs(self.catalog, ["B99"])

    def test_expected_criteria_are_not_sent_to_model(self):
        messages = RUNNER.build_messages("system instructions", self.catalog["cases"][0])
        self.assertEqual(messages, [
            {"role": "system", "content": "system instructions"},
            {"role": "user", "content": "conflict"},
        ])
        self.assertNotIn("private criteria", str(messages))

    def test_runner_uses_isolated_two_message_conversation(self):
        messages = RUNNER.build_messages("prompt", self.catalog["cases"][1])
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0]["role"], "system")
        self.assertEqual(messages[1]["role"], "user")

    def test_atomic_checkpoint_can_be_read_back(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "state.json"
            RUNNER.atomic_write_json(path, {"results": [{"case_id": "B01"}]})
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["results"][0]["case_id"], "B01")
            self.assertFalse(path.with_name("state.json.tmp").exists())

    def test_existing_evidence_is_verified_against_identity(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "B01-run1.json"
            evidence = {
                "case_id": "B01", "run": 1, "model": "test-model",
                "prompt_sha256": "abc", "scenario_input": "conflict",
                "response": "captured",
            }
            RUNNER.atomic_write_json(path, evidence)
            result = RUNNER.validate_existing_evidence(path, self.catalog["cases"][0], 1, "test-model", "abc")
            self.assertEqual(result["response"], "captured")

    def test_mismatched_evidence_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "B01-run1.json"
            RUNNER.atomic_write_json(path, {
                "case_id": "B01", "run": 1, "model": "other-model",
                "prompt_sha256": "abc", "scenario_input": "conflict", "response": "captured",
            })
            with self.assertRaises(ValueError):
                RUNNER.validate_existing_evidence(path, self.catalog["cases"][0], 1, "test-model", "abc")

    def test_missing_evidence_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "missing.json"
            with self.assertRaises(ValueError):
                RUNNER.validate_existing_evidence(path, self.catalog["cases"][0], 1, "test-model", "abc")

    def test_prompt_hash_is_deterministic(self):
        self.assertEqual(RUNNER.sha256_text("prompt"), RUNNER.sha256_text("prompt"))
        self.assertNotEqual(RUNNER.sha256_text("prompt"), RUNNER.sha256_text("changed"))


if __name__ == "__main__":
    unittest.main()
