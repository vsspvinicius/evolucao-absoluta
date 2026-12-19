"""Tests for behavioral provenance auditing."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("audit_run_provenance", ROOT / "scripts/audit_run_provenance.py")
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class ProvenanceAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.prompt = self.root / "prompt.md"
        self.catalog = self.root / "catalog.json"
        self.evidence_dir = self.root / "evidence"
        self.evidence_dir.mkdir()
        self.results_path = self.root / "results.json"
        self.prompt.write_text("system prompt", encoding="utf-8")
        self.catalog.write_text('{"cases":[{"id":"B01"}]}', encoding="utf-8")
        self.commit = "a" * 40
        self.evidence = {
            "case_id": "B01", "run": 1, "prompt_sha256": AUDIT.sha256_file(self.prompt),
            "catalog_sha256": AUDIT.sha256_file(self.catalog), "commit_under_test": self.commit,
            "model": "model-x", "platform": "test", "response": "captured",
            "captured_at_utc": "2026-12-18T10:00:00+00:00",
        }
        self.evidence_path = self.evidence_dir / "B01-run1.json"
        self.evidence_path.write_text(json.dumps(self.evidence), encoding="utf-8")
        self.results = {
            "commit_under_test": self.commit,
            "environment": {
                "prompt_sha256": AUDIT.sha256_file(self.prompt),
                "catalog_sha256": AUDIT.sha256_file(self.catalog),
                "commit_under_test": self.commit, "model": "model-x", "platform": "test",
                "checkpoint_config": {
                    "prompt_sha256": AUDIT.sha256_file(self.prompt),
                    "catalog_sha256": AUDIT.sha256_file(self.catalog),
                    "commit_under_test": self.commit,
                },
            },
            "results": [{
                "case_id": "B01", "run": 1, "evidence_reference": "B01-run1.json",
                "evidence_sha256": AUDIT.sha256_file(self.evidence_path),
            }],
        }
        self.results_path.write_text(json.dumps(self.results), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def run_audit(self):
        return AUDIT.audit(self.results_path, self.prompt, self.catalog, self.evidence_dir)

    def test_complete_provenance_clean(self):
        self.assertEqual(self.run_audit()["status"], "CLEAN")

    def test_prompt_mismatch_blocked(self):
        self.prompt.write_text("changed prompt", encoding="utf-8")
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_catalog_mismatch_blocked(self):
        self.catalog.write_text('{"cases":[]}', encoding="utf-8")
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_evidence_commit_mismatch_blocked(self):
        self.evidence["commit_under_test"] = "b" * 40
        self.evidence_path.write_text(json.dumps(self.evidence), encoding="utf-8")
        self.results["results"][0]["evidence_sha256"] = AUDIT.sha256_file(self.evidence_path)
        self.results_path.write_text(json.dumps(self.results), encoding="utf-8")
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_evidence_digest_mismatch_blocked(self):
        self.results["results"][0]["evidence_sha256"] = "0" * 64
        self.results_path.write_text(json.dumps(self.results), encoding="utf-8")
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_duplicate_record_blocked(self):
        self.results["results"].append(dict(self.results["results"][0]))
        self.results_path.write_text(json.dumps(self.results), encoding="utf-8")
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_path_traversal_blocked(self):
        self.results["results"][0]["evidence_reference"] = "../outside.json"
        self.results_path.write_text(json.dumps(self.results), encoding="utf-8")
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_missing_evidence_blocked(self):
        self.results["results"][0]["evidence_reference"] = "missing.json"
        self.results_path.write_text(json.dumps(self.results), encoding="utf-8")
        self.assertEqual(self.run_audit()["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
