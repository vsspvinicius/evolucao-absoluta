"""Tests for opportunity diagnosis and traceable proposal generation."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("opportunity_engine", ROOT / "scripts/opportunity_engine.py")
ENGINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ENGINE)
DECISION_SPEC = importlib.util.spec_from_file_location("decision_engine", ROOT / "scripts/decision_engine.py")
DECISION = importlib.util.module_from_spec(DECISION_SPEC)
DECISION_SPEC.loader.exec_module(DECISION)
DATA = json.loads((ROOT / "architecture/opportunity_diagnostic.example.json").read_text(encoding="utf-8"))
INVENTORY = json.loads((ROOT / "architecture/capability_map.json").read_text(encoding="utf-8"))


class OpportunityEngineTests(unittest.TestCase):
    def test_example_is_reviewable(self):
        result = ENGINE.diagnose(DATA, INVENTORY)
        self.assertIn(result["status"], {"REVIEW_REQUIRED", "READY_FOR_HUMAN_REVIEW"})

    def test_outputs_decision_engine_compatible_proposals(self):
        result = ENGINE.diagnose(DATA, INVENTORY)
        payload = result["decision_engine_input"]
        self.assertEqual(payload["schema_version"], "1.0")
        self.assertEqual(len(payload["proposals"]), len(DATA["opportunities"]))
        self.assertTrue(all("evidence_note" in p for p in payload["proposals"]))

    def test_generated_proposals_are_accepted_by_decision_engine(self):
        result = ENGINE.diagnose(DATA, INVENTORY)
        decision = DECISION.evaluate(result["decision_engine_input"])
        self.assertNotEqual(decision["status"], "BLOCKED")
        self.assertLessEqual(decision["portfolio"]["total_effort"], DATA["budget"])

    def test_hypothesis_is_not_promoted_to_fact(self):
        result = ENGINE.diagnose(DATA, INVENTORY)
        self.assertTrue(any("hipótese" in warning.lower() for warning in result["warnings"]))
        self.assertEqual(result["observations"][2]["evidence_type"], "hypothesis")

    def test_confidence_cannot_exceed_weakest_source(self):
        result = ENGINE.diagnose(DATA, INVENTORY)
        proposal = next(p for p in result["opportunities"] if p["id"] == "OPP-002")
        self.assertEqual(proposal["confidence"], 2)

    def test_structural_leverage_is_explicitly_not_runtime_bottleneck(self):
        result = ENGINE.diagnose(DATA, INVENTORY)
        self.assertTrue(all("não comprova gargalo" in item["interpretation"] for item in result["structural_leverage"]))

    def test_missing_observation_reference_blocks(self):
        data = json.loads(json.dumps(DATA))
        data["opportunities"][0]["trigger_observation_ids"] = ["OBS-404"]
        self.assertEqual(ENGINE.diagnose(data, INVENTORY)["status"], "BLOCKED")

    def test_missing_source_for_observed_fact_blocks(self):
        data = json.loads(json.dumps(DATA))
        data["observations"][0]["source"] = ""
        self.assertEqual(ENGINE.diagnose(data, INVENTORY)["status"], "BLOCKED")

    def test_invalid_rating_blocks(self):
        data = json.loads(json.dumps(DATA))
        data["opportunities"][0]["impact"] = 9
        self.assertEqual(ENGINE.diagnose(data, INVENTORY)["status"], "BLOCKED")

    def test_unknown_capability_blocks(self):
        data = json.loads(json.dumps(DATA))
        data["observations"][0]["affected_capabilities"] = ["CAP-999"]
        self.assertEqual(ENGINE.diagnose(data, INVENTORY)["status"], "BLOCKED")

    def test_missing_architecture_dependency_blocks(self):
        inventory = json.loads(json.dumps(INVENTORY))
        inventory["capabilities"][0]["depends_on"] = ["CAP-999"]
        self.assertEqual(ENGINE.diagnose(DATA, inventory)["status"], "BLOCKED")

    def test_observation_ids_must_be_unique(self):
        data = json.loads(json.dumps(DATA))
        data["observations"].append(dict(data["observations"][0]))
        self.assertEqual(ENGINE.diagnose(data, INVENTORY)["status"], "BLOCKED")

    def test_empty_opportunities_is_valid_diagnostic(self):
        data = json.loads(json.dumps(DATA))
        data["opportunities"] = []
        result = ENGINE.diagnose(data, INVENTORY)
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertEqual(result["decision_engine_input"]["proposals"], [])

    def test_cli_outputs_are_valid_json_with_real_trailing_newline(self):
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "report.json"
            proposals = Path(directory) / "proposals.json"
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts/opportunity_engine.py"),
                 str(ROOT / "architecture/opportunity_diagnostic.example.json"),
                 "--inventory", str(ROOT / "architecture/capability_map.json"),
                 "--output", str(report), "--proposals-output", str(proposals)],
                cwd=directory, capture_output=True, text=True
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            for path in (report, proposals):
                raw = path.read_bytes()
                self.assertTrue(raw.endswith(b"\n"))
                json.loads(raw.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
