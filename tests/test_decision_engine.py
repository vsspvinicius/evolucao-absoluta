"""Tests for the decision and resource allocation engine."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("decision_engine", ROOT / "scripts/decision_engine.py")
ENGINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ENGINE)
EXAMPLE = json.loads((ROOT / "architecture/improvement_proposals.example.json").read_text(encoding="utf-8"))


class DecisionEngineTests(unittest.TestCase):
    def test_example_produces_portfolio_within_budget(self):
        report = ENGINE.evaluate(EXAMPLE)
        self.assertNotEqual(report["status"], "BLOCKED")
        self.assertLessEqual(report["portfolio"]["total_effort"], EXAMPLE["budget"])

    def test_authorization_required_is_never_selected(self):
        report = ENGINE.evaluate(EXAMPLE)
        selected = {item["id"] for item in report["portfolio"]["selected"]}
        self.assertNotIn("IMP-005", selected)

    def test_dependency_must_be_selected_with_dependent(self):
        data = json.loads(json.dumps(EXAMPLE))
        data["budget"] = 4
        data["proposals"] = [data["proposals"][0], data["proposals"][3]]
        report = ENGINE.evaluate(data)
        selected = {item["id"] for item in report["portfolio"]["selected"]}
        self.assertFalse("IMP-004" in selected and "IMP-001" not in selected)

    def test_unknown_dependency_blocks(self):
        data = json.loads(json.dumps(EXAMPLE))
        data["proposals"][0]["depends_on"] = ["IMP-404"]
        self.assertEqual(ENGINE.evaluate(data)["status"], "BLOCKED")

    def test_dependency_cycle_blocks(self):
        data = json.loads(json.dumps(EXAMPLE))
        data["proposals"][0]["depends_on"] = ["IMP-004"]
        self.assertEqual(ENGINE.evaluate(data)["status"], "BLOCKED")

    def test_invalid_score_blocks(self):
        data = json.loads(json.dumps(EXAMPLE))
        data["proposals"][0]["impact"] = 6
        self.assertEqual(ENGINE.evaluate(data)["status"], "BLOCKED")

    def test_duplicate_ids_block(self):
        data = json.loads(json.dumps(EXAMPLE))
        data["proposals"].append(dict(data["proposals"][0]))
        self.assertEqual(ENGINE.evaluate(data)["status"], "BLOCKED")

    def test_budget_is_respected(self):
        data = json.loads(json.dumps(EXAMPLE))
        data["budget"] = 1
        report = ENGINE.evaluate(data)
        self.assertLessEqual(report["portfolio"]["total_effort"], 1)

    def test_empty_portfolio_allowed_when_no_proposal_fits(self):
        data = json.loads(json.dumps(EXAMPLE))
        data["budget"] = 0
        report = ENGINE.evaluate(data)
        self.assertEqual(report["portfolio"]["selected"], [])
        self.assertEqual(report["portfolio"]["total_effort"], 0)

    def test_proposal_limit_blocks_excessive_search(self):
        data = json.loads(json.dumps(EXAMPLE))
        data["proposals"] = data["proposals"] * 5
        self.assertEqual(ENGINE.evaluate(data)["status"], "BLOCKED")

    def test_cli_output_is_valid_json_with_real_trailing_newline(self):
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "decision.json"
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts/decision_engine.py"),
                 str(ROOT / "architecture/improvement_proposals.example.json"),
                 "--output", str(output)],
                cwd=directory, capture_output=True, text=True
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            raw = output.read_bytes()
            self.assertTrue(raw.endswith(b"\n"))
            json.loads(raw.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
