"""Tests for capability architecture auditing."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("audit_architecture", ROOT / "scripts/audit_architecture.py")
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)
INVENTORY = json.loads((ROOT / "architecture/capability_map.json").read_text(encoding="utf-8"))


class ArchitectureAuditTests(unittest.TestCase):
    def test_canonical_inventory_has_valid_graph(self):
        report = AUDIT.audit(INVENTORY)
        self.assertNotEqual(report["status"], "BLOCKED", report["errors"])
        self.assertEqual(report["summary"]["capabilities"], 12)
        self.assertEqual(report["summary"]["dependency_edges"], 22)

    def test_unknown_dependency_blocks(self):
        data = json.loads(json.dumps(INVENTORY))
        data["capabilities"][0]["depends_on"] = ["CAP-404"]
        report = AUDIT.audit(data)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("dependência inexistente" in error for error in report["errors"]))

    def test_cycle_blocks(self):
        data = json.loads(json.dumps(INVENTORY))
        data["capabilities"][0]["depends_on"] = ["CAP-012"]
        report = AUDIT.audit(data)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("Ciclos" in error for error in report["errors"]))

    def test_duplicate_ids_block(self):
        data = json.loads(json.dumps(INVENTORY))
        data["capabilities"].append(dict(data["capabilities"][0]))
        report = AUDIT.audit(data)
        self.assertTrue(any("ID duplicado" in error for error in report["errors"]))

    def test_invalid_test_case_blocks(self):
        data = json.loads(json.dumps(INVENTORY))
        data["capabilities"][0]["test_cases"] = ["B99"]
        self.assertEqual(AUDIT.audit(data)["status"], "BLOCKED")

    def test_missing_test_mapping_warns(self):
        data = json.loads(json.dumps(INVENTORY))
        data["capabilities"][0]["test_cases"] = []
        report = AUDIT.audit(data)
        self.assertEqual(report["status"], "REVIEW_REQUIRED")
        self.assertIn("CAP-001", report["capabilities_without_test_mapping"])

    def test_impact_analysis_finds_transitive_dependents(self):
        report = AUDIT.audit(INVENTORY)
        self.assertIn("CAP-012", report["downstream_impact"]["CAP-001"])

    def test_high_status_does_not_claim_validation(self):
        data = json.loads(json.dumps(INVENTORY))
        data["capabilities"][0]["status"] = "behaviorally_validated"
        report = AUDIT.audit(data)
        self.assertTrue(any("requer evidência externa" in warning for warning in report["warnings"]))

    def test_bad_schema_blocks(self):
        self.assertEqual(AUDIT.audit({"schema_version":"2.0","capabilities":[]})["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
