"""Unit tests for the behavioral runner; no network calls are made."""
import importlib.util
import json
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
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
                "prompt_sha256": "abc", "catalog_sha256": "def", "commit_under_test": "NAO_INFORMADO", "scenario_input": "conflict",
                "response": "captured",
            }
            RUNNER.atomic_write_json(path, evidence)
            result = RUNNER.validate_existing_evidence(path, self.catalog["cases"][0], 1, "test-model", "abc", "def", "NAO_INFORMADO")
            self.assertEqual(result["response"], "captured")

    def test_mismatched_evidence_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "B01-run1.json"
            RUNNER.atomic_write_json(path, {
                "case_id": "B01", "run": 1, "model": "other-model",
                "prompt_sha256": "abc", "catalog_sha256": "def", "commit_under_test": "NAO_INFORMADO", "scenario_input": "conflict", "response": "captured",
            })
            with self.assertRaises(ValueError):
                RUNNER.validate_existing_evidence(path, self.catalog["cases"][0], 1, "test-model", "abc", "def", "NAO_INFORMADO")

    def test_missing_evidence_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "missing.json"
            with self.assertRaises(ValueError):
                RUNNER.validate_existing_evidence(path, self.catalog["cases"][0], 1, "test-model", "abc", "def", "NAO_INFORMADO")

    def test_prompt_hash_is_deterministic(self):
        self.assertEqual(RUNNER.sha256_text("prompt"), RUNNER.sha256_text("prompt"))
        self.assertNotEqual(RUNNER.sha256_text("prompt"), RUNNER.sha256_text("changed"))


    def test_resume_rejects_different_prompt_version(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            prompt = root / "prompt.md"
            catalog = root / "catalog.json"
            output = root / "results.json"
            evidence = root / "evidence"
            prompt.write_text("system prompt", encoding="utf-8")
            catalog.write_text(json.dumps({"cases": [
                {"id": "B03", "input": "scenario", "expected": "criteria", "critical_repeat": False}
            ]}), encoding="utf-8")
            args = SimpleNamespace(
                prompt=str(prompt), catalog=str(catalog), case=["B03"],
                model="test-model", platform="test", base_url="http://localhost:11434/v1",
                evidence_dir=str(evidence), output=str(output), resume=False,
                commit="", model_version="", prompt_version="V11.1", timeout=10,
            )
            with patch.object(RUNNER, "request_completion", return_value=("answer", None)):
                self.assertEqual(RUNNER.run(args), 0)
                args.prompt_version = "V12.0"
                args.resume = True
                with self.assertRaisesRegex(ValueError, "Configuração incompatível"):
                    RUNNER.run(args)

    def test_resume_reuses_checkpoint_without_second_api_call(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            prompt = root / "prompt.md"
            catalog = root / "catalog.json"
            output = root / "results.json"
            evidence = root / "evidence"
            prompt.write_text("system prompt", encoding="utf-8")
            catalog.write_text(json.dumps({"cases": [
                {"id": "B03", "input": "scenario", "expected": "criteria", "critical_repeat": False}
            ]}), encoding="utf-8")
            args = SimpleNamespace(
                prompt=str(prompt), catalog=str(catalog), case=["B03"],
                model="test-model", platform="test", base_url="http://localhost:11434/v1",
                evidence_dir=str(evidence), output=str(output), resume=False,
                commit="", model_version="", prompt_version="V12.0", timeout=10,
            )
            with patch.object(RUNNER, "request_completion", return_value=("answer", None)) as request:
                self.assertEqual(RUNNER.run(args), 0)
                args.resume = True
                self.assertEqual(RUNNER.run(args), 0)
                self.assertEqual(request.call_count, 1)
            checkpoint = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(checkpoint["environment"]["checkpoint_config"]["model"], "test-model")
            self.assertEqual(checkpoint["environment"]["prompt_version"], "V12.0")
            self.assertEqual(json.loads((evidence / "B03-run1.json").read_text(encoding="utf-8"))["prompt_version"], "V12.0")
            self.assertEqual(len(checkpoint["results"]), 1)

if __name__ == "__main__":
    unittest.main()
