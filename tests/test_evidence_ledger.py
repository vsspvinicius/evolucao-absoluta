"""Tests for the hash-chained evidence ledger."""
import importlib.util, json, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("evidence_ledger", ROOT / "scripts/evidence_ledger.py")
LEDGER = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(LEDGER)

class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = Path(self.tmp.name)
        self.ev = self.root / "evidence"; self.ev.mkdir()
        self.results = {"commit_under_test":"abc123", "environment":{"model":"model-x","prompt_sha256":"a"*64,"catalog_sha256":"b"*64}, "results":[]}
        for cid, run in [("B01",1),("B01",2),("B02",1)]:
            path = self.ev / f"{cid}-run{run}.json"; path.write_text('{"response":"ok"}',encoding="utf-8")
            self.results["results"].append({"case_id":cid,"run":run,"evidence_reference":path.name,"evidence_sha256":LEDGER.file_hash(path)})
    def tearDown(self): self.tmp.cleanup()
    def test_build_and_verify(self):
        data = LEDGER.build_ledger(self.results,self.ev)
        self.assertEqual(LEDGER.verify_ledger(data,self.results,self.ev)["status"],"CLEAN")
    def test_event_tampering_detected(self):
        data = LEDGER.build_ledger(self.results,self.ev); data["events"][0]["payload"]["model"]="changed"
        self.assertEqual(LEDGER.verify_ledger(data,self.results,self.ev)["status"],"BLOCKED")
    def test_chain_reordering_detected(self):
        data = LEDGER.build_ledger(self.results,self.ev); data["events"].reverse()
        self.assertEqual(LEDGER.verify_ledger(data,self.results,self.ev)["status"],"BLOCKED")
    def test_evidence_tampering_detected(self):
        data = LEDGER.build_ledger(self.results,self.ev)
        (self.ev/"B01-run1.json").write_text('{"response":"changed"}',encoding="utf-8")
        self.assertEqual(LEDGER.verify_ledger(data,self.results,self.ev)["status"],"BLOCKED")
    def test_outside_path_rejected(self):
        self.results["results"][0]["evidence_reference"]="../outside.json"
        with self.assertRaises(ValueError): LEDGER.build_ledger(self.results,self.ev)
    def test_digest_mismatch_rejected_at_creation(self):
        self.results["results"][0]["evidence_sha256"]="0"*64
        with self.assertRaises(ValueError): LEDGER.build_ledger(self.results,self.ev)

if __name__ == "__main__": unittest.main()
