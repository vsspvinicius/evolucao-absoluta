"""Unit tests for the behavioral runner; no network calls are made."""
import importlib.util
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


if __name__ == "__main__":
    unittest.main()
