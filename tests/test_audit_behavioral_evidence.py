"""Unit tests for the read-only behavioral evidence auditor."""
import importlib.util, json, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("evidence_audit", ROOT / "scripts/audit_behavioral_evidence.py")
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.ev = self.root / "evidence"
        self.ev.mkdir()
        self.catalog = {"cases": [{"id": f"B{i:02d}", "input": f"input-{i}", "critical_repeat": i in (1, 2, 6, 7, 8, 12, 13, 14, 15)} for i in range(1, 16)]}
        self.results = {"environment": {"model": "model-x"}, "results": []}
        for cid, runs in AUDIT.expected_runs(self.catalog).items():
            for run in runs:
                data = {"case_id": cid, "run": run, "scenario_input": self.catalog["cases"][int(cid[1:])-1]["input"],
                        "model": "model-x", "prompt_sha256": "a"*64, "response": "answer",
                        "captured_at_utc": "2026-12-18T12:00:00+00:00", "platform": "test", "base_url": "http://localhost/v1"}
                path = self.ev / f"{cid}-run{run}.json"
                path.write_text(json.dumps(data), encoding="utf-8")
                self.results["results"].append({"case_id": cid, "run": run, "evidence_reference": path.name,
                                                "evidence_sha256": AUDIT.sha256_file(path)})
    def tearDown(self):
        self.temp.cleanup()
    def codes(self):
        return [x["code"] for x in AUDIT.audit(self.results, self.catalog, self.ev)["issues"]]
    def test_catalog_drives_15_cases_and_24_runs(self):
        expected = AUDIT.expected_runs(self.catalog)
        self.assertEqual(len(expected), 15)
        self.assertEqual(sum(len(r) for r in expected.values()), 24)
        self.assertEqual(expected["B15"], {1, 2})
        self.assertEqual(AUDIT.audit(self.results, self.catalog, self.ev)["status"], "CLEAN")

    def test_duplicate_catalog_id_is_rejected(self):
        bad = {"cases": self.catalog["cases"] + [dict(self.catalog["cases"][0])]}
        self.assertIn("INVALID_CATALOG", [x["code"] for x in AUDIT.audit(self.results, bad, self.ev)["issues"]])

    def test_non_boolean_repeat_is_rejected(self):
        bad = json.loads(json.dumps(self.catalog)); bad["cases"][0]["critical_repeat"] = 1
        self.assertIn("INVALID_CATALOG", [x["code"] for x in AUDIT.audit(self.results, bad, self.ev)["issues"]])

    def test_clean_battery(self):
        self.assertEqual(AUDIT.audit(self.results, self.catalog, self.ev)["status"], "CLEAN")
    def test_hash_tampering(self):
        (self.ev/"B01-run1.json").write_text('{"changed":true}', encoding="utf-8")
        self.assertIn("HASH_MISMATCH", self.codes())
    def test_path_traversal(self):
        self.results["results"][0]["evidence_reference"] = "../outside.json"
        self.assertIn("PATH_ESCAPE", self.codes())
    def test_duplicate(self):
        self.results["results"].append(dict(self.results["results"][0]))
        self.assertIn("DUPLICATE_RUN", self.codes())
    def test_missing_run(self):
        self.results["results"].pop()
        self.assertIn("MISSING_RECORD", self.codes())
    def test_partial_audit_downgrades_only_missing_runs(self):
        self.results["results"].pop()
        report = AUDIT.audit(self.results, self.catalog, self.ev, allow_incomplete=True)
        self.assertEqual(report["status"], "WARNING")
        self.assertEqual(report["summary"]["error"], 0)
        self.assertGreater(report["summary"]["warning"], 0)
        self.assertIn("MISSING_RECORD", [x["code"] for x in report["issues"]])
    def test_metadata_mismatch(self):
        p = self.ev/"B01-run1.json"
        data = json.loads(p.read_text(encoding="utf-8")); data["scenario_input"] = "tampered"
        p.write_text(json.dumps(data), encoding="utf-8")
        self.results["results"][0]["evidence_sha256"] = AUDIT.sha256_file(p)
        self.assertIn("METADATA_MISMATCH", self.codes())
    def test_missing_digest(self):
        del self.results["results"][0]["evidence_sha256"]
        self.assertIn("MISSING_DIGEST", self.codes())
    def test_invalid_json(self):
        (self.ev/"B01-run1.json").write_text("{", encoding="utf-8")
        self.assertIn("INVALID_EVIDENCE_JSON", self.codes())
    def test_missing_response(self):
        p = self.ev/"B01-run1.json"
        data = json.loads(p.read_text(encoding="utf-8")); del data["response"]
        p.write_text(json.dumps(data), encoding="utf-8")
        self.results["results"][0]["evidence_sha256"] = AUDIT.sha256_file(p)
        self.assertIn("MISSING_RESPONSE", self.codes())
    def test_provenance_warning(self):
        p = self.ev/"B01-run1.json"
        data = json.loads(p.read_text(encoding="utf-8")); del data["platform"]
        p.write_text(json.dumps(data), encoding="utf-8")
        self.results["results"][0]["evidence_sha256"] = AUDIT.sha256_file(p)
        self.assertEqual(AUDIT.audit(self.results, self.catalog, self.ev)["status"], "WARNING")

if __name__ == "__main__":
    unittest.main()
