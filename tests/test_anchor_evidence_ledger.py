"""Unit tests for evidence-ledger integrity anchors."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("anchor_evidence_ledger", ROOT / "scripts/anchor_evidence_ledger.py")
ANCHOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ANCHOR)


class AnchorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.ledger_path = self.root / "ledger.json"
        self.anchor_path = self.root / "anchor.json"
        self.ledger = {
            "schema_version": "1.0", "algorithm": "SHA-256",
            "event_count": 1, "head_hash": "a" * 64,
            "events": [{"sequence": 1, "event_hash": "a" * 64}],
        }
        self.ledger_path.write_text(json.dumps(self.ledger), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_create_and_verify_clean(self):
        ANCHOR.create_anchor(self.ledger_path, self.anchor_path, "abcdef1234567")
        self.assertEqual(ANCHOR.verify_anchor(self.anchor_path)["status"], "CLEAN")

    def test_ledger_digest_mismatch(self):
        ANCHOR.create_anchor(self.ledger_path, self.anchor_path)
        self.ledger_path.write_text(json.dumps({**self.ledger, "changed": True}), encoding="utf-8")
        self.assertIn("SHA-256 do arquivo ledger diverge da âncora.", ANCHOR.verify_anchor(self.anchor_path)["issues"])

    def test_head_mismatch(self):
        ANCHOR.create_anchor(self.ledger_path, self.anchor_path)
        anchor = json.loads(self.anchor_path.read_text(encoding="utf-8"))
        anchor["head_hash"] = "b" * 64
        self.anchor_path.write_text(json.dumps(anchor), encoding="utf-8")
        self.assertIn("head_hash diverge do ledger.", ANCHOR.verify_anchor(self.anchor_path)["issues"])

    def test_event_count_mismatch(self):
        ANCHOR.create_anchor(self.ledger_path, self.anchor_path)
        anchor = json.loads(self.anchor_path.read_text(encoding="utf-8"))
        anchor["event_count"] = 2
        self.anchor_path.write_text(json.dumps(anchor), encoding="utf-8")
        self.assertIn("event_count diverge do ledger.", ANCHOR.verify_anchor(self.anchor_path)["issues"])

    def test_path_traversal_rejected(self):
        ANCHOR.create_anchor(self.ledger_path, self.anchor_path)
        anchor = json.loads(self.anchor_path.read_text(encoding="utf-8"))
        anchor["ledger_reference"] = "../outside.json"
        self.anchor_path.write_text(json.dumps(anchor), encoding="utf-8")
        self.assertEqual(ANCHOR.verify_anchor(self.anchor_path)["status"], "BLOCKED")

    def test_invalid_timestamp(self):
        ANCHOR.create_anchor(self.ledger_path, self.anchor_path)
        anchor = json.loads(self.anchor_path.read_text(encoding="utf-8"))
        anchor["created_at_utc"] = "not-a-timeZ"
        self.anchor_path.write_text(json.dumps(anchor), encoding="utf-8")
        self.assertIn("created_at_utc inválido.", ANCHOR.verify_anchor(self.anchor_path)["issues"])

    def test_overwrite_refused(self):
        ANCHOR.create_anchor(self.ledger_path, self.anchor_path)
        with self.assertRaises(FileExistsError):
            ANCHOR.create_anchor(self.ledger_path, self.anchor_path)

    def test_ledger_must_be_inside_anchor_directory(self):
        other = self.root.parent / (self.root.name + "-outside-ledger.json")
        try:
            other.write_text(json.dumps(self.ledger), encoding="utf-8")
            with self.assertRaises(ValueError):
                ANCHOR.create_anchor(other, self.anchor_path)
        finally:
            other.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
