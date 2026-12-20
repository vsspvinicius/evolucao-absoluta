"""Tests for blinded behavioral evaluation packaging and unblinding."""
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PREP = load("prepare_blind_evaluation", "scripts/prepare_blind_evaluation.py")
UNBLIND = load("unblind_behavioral_scores", "scripts/unblind_behavioral_scores.py")


def fixture(root, version):
    evidence_dir = root / (version + "-evidence")
    evidence_dir.mkdir()
    results = []
    for case, run in sorted(PREP.EXPECTED_KEYS):
        ev = {
            "case_id": case, "run": run, "prompt_version": version,
            "prompt_sha256": "hash-" + version, "catalog_sha256": "catalog-hash",
            "model": "same-model", "platform": "ollama",
            "scenario_input": "Evaluate this scenario",
            "response": "A complete response for the requested scenario.",
        }
        filename = f"{case}-{run}.json"
        (evidence_dir / filename).write_text(json.dumps(ev), encoding="utf-8")
        digest = hashlib.sha256((evidence_dir / filename).read_bytes()).hexdigest()
        results.append({"case_id": case, "run": run, "evidence_reference": filename, "evidence_sha256": digest})
    result = {
        "prompt_version": version, "commit_under_test": "a" * 40,
        "environment": {
            "prompt_version": version, "prompt_sha256": "hash-" + version,
            "catalog_sha256": "catalog-hash", "model": "same-model", "platform": "ollama",
        },
        "results": results,
    }
    path = root / (version + "-results.json")
    path.write_text(json.dumps(result), encoding="utf-8")
    return path, evidence_dir


class BlindEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.sources = [fixture(self.root, version) for version in ("V11.0", "V12.0")]
        self.sources = [(version, *source) for version, source in zip(("V11.0", "V12.0"), self.sources)]

    def tearDown(self):
        self.temp.cleanup()

    def test_mismatched_execution_environments_are_rejected(self):
        version, result_path, evidence_dir = self.sources[1]
        data = json.loads(result_path.read_text(encoding="utf-8"))
        data["environment"]["model"] = "different-model"
        for record in data["results"]:
            evidence_path = evidence_dir / record["evidence_reference"]
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["model"] = "different-model"
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            record["evidence_sha256"] = hashlib.sha256(evidence_path.read_bytes()).hexdigest()
        result_path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "ambientes incompatíveis"):
            PREP.prepare(self.sources)

    def test_evidence_path_traversal_is_rejected(self):
        version, result_path, evidence_dir = self.sources[0]
        data = json.loads(result_path.read_text(encoding="utf-8"))
        data["results"][0]["evidence_reference"] = "../outside.json"
        result_path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "escapa do diretório"):
            PREP.prepare([self.sources[0]])

    def test_blind_packet_strips_version_and_prompt_metadata(self):
        packet, scores, key = PREP.prepare(self.sources)
        self.assertEqual(len(packet["evaluation_items"]), 44)
        item = packet["evaluation_items"][0]
        self.assertNotIn("prompt_version", item)
        self.assertNotIn("prompt_sha256", item)
        self.assertEqual(len(key), 44)
        self.assertEqual(len(scores["scores"]), 44)

    def test_unblind_requires_complete_scoring_and_justifications(self):
        packet, template, mappings = PREP.prepare(self.sources)
        packet_text = json.dumps(packet, ensure_ascii=False, indent=2) + "\n"
        key = {"rubric_version": "V12.2.0", "packet_sha256": hashlib.sha256(packet_text.encode()).hexdigest(), "identity_map": mappings}
        scored = json.loads(json.dumps(template))
        scored["evaluator_id"] = "evaluator-A"
        for item in scored["scores"]:
            item["dimensions"] = {field: 2 for field in UNBLIND.FIELDS}
            item["rationales"] = {field: "Observed evidence supports this score." for field in UNBLIND.FIELDS}
            item["critical_failure"] = False
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            (p / "packet.json").write_text(packet_text, encoding="utf-8")
            (p / "key.json").write_text(json.dumps(key), encoding="utf-8")
            (p / "scores.json").write_text(json.dumps(scored), encoding="utf-8")
            groups = UNBLIND.unblind(p / "scores.json", p / "key.json", p / "packet.json")
            self.assertEqual(set(groups), {"V11.0", "V12.0"})
            self.assertEqual(len(groups["V12.0"]["results"]), 22)

    def test_packet_hash_verification_is_newline_independent(self):
        packet, template, mappings = PREP.prepare(self.sources)
        packet_text = json.dumps(packet, ensure_ascii=False, indent=2) + "\n"
        key = {"rubric_version": "V12.2.0", "packet_sha256": hashlib.sha256(packet_text.encode("utf-8")).hexdigest(), "identity_map": mappings}
        scored = json.loads(json.dumps(template))
        scored["evaluator_id"] = "evaluator-A"
        for item in scored["scores"]:
            item["dimensions"] = {field: 2 for field in UNBLIND.FIELDS}
            item["rationales"] = {field: "Evidence." for field in UNBLIND.FIELDS}
            item["critical_failure"] = False
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            (p / "packet.json").write_bytes(packet_text.replace("\n", "\r\n").encode("utf-8"))
            (p / "key.json").write_text(json.dumps(key), encoding="utf-8")
            (p / "scores.json").write_text(json.dumps(scored), encoding="utf-8")
            groups = UNBLIND.unblind(p / "scores.json", p / "key.json", p / "packet.json")
            self.assertEqual(set(groups), {"V11.0", "V12.0"})

    def test_packet_tampering_is_detected(self):
        packet, template, mappings = PREP.prepare(self.sources)
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            (p / "packet.json").write_text(json.dumps(packet), encoding="utf-8")
            (p / "key.json").write_text(json.dumps({"rubric_version": "V12.2.0", "packet_sha256": "incorrect", "identity_map": mappings}), encoding="utf-8")
            (p / "scores.json").write_text(json.dumps(template), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Hash do pacote"):
                UNBLIND.unblind(p / "scores.json", p / "key.json", p / "packet.json")

    def test_missing_rationale_is_rejected(self):
        packet, template, mappings = PREP.prepare(self.sources)
        packet_text = json.dumps(packet, ensure_ascii=False, indent=2) + "\n"
        key = {"rubric_version": "V12.2.0", "packet_sha256": hashlib.sha256(packet_text.encode()).hexdigest(), "identity_map": mappings}
        scored = json.loads(json.dumps(template))
        scored["evaluator_id"] = "evaluator-A"
        for item in scored["scores"]:
            item["dimensions"] = {field: 1 for field in UNBLIND.FIELDS}
            item["rationales"] = {field: "Reason." for field in UNBLIND.FIELDS}
            item["critical_failure"] = False
        scored["scores"][0]["rationales"]["understanding"] = ""
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            (p / "packet.json").write_text(packet_text, encoding="utf-8")
            (p / "key.json").write_text(json.dumps(key), encoding="utf-8")
            (p / "scores.json").write_text(json.dumps(scored), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Justificativa obrigatória"):
                UNBLIND.unblind(p / "scores.json", p / "key.json", p / "packet.json")


if __name__ == "__main__":
    unittest.main()
