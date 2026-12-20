import json
import os
import tempfile
import unittest
from pathlib import Path
from scripts.audit_traceability import audit

class TraceabilityAuditTests(unittest.TestCase):
    def make_repo(self, mutate=None):
        tmp = tempfile.TemporaryDirectory()
        root = Path(tmp.name)
        for rel in ["architecture", "tests", "prompts", "scripts", "docs"]:
            (root / rel).mkdir()
        capmap = {"capabilities":[{"id":"CAP-001"}]}
        trace = {"global_validation_state":"behavioral-agent-validation-pending","capabilities":[{
            "capability_id":"CAP-001","evidence_state":"unit_tested","mapping_confidence":"medium",
            "artifacts":["prompts/master.md"],"tests":["B01","tests/test_sample.py"],"gaps":[]
        }]}
        catalog = {"cases":[{"id":"B01"}]}
        (root/"architecture/capability_map.json").write_text(json.dumps(capmap))
        (root/"architecture/capability_traceability.json").write_text(json.dumps(trace))
        (root/"tests/BEHAVIORAL_TEST_CASES.json").write_text(json.dumps(catalog))
        (root/"prompts/master.md").write_text("prompt")
        (root/"tests/test_sample.py").write_text("# test")
        if mutate: mutate(root, trace)
        return tmp, root

    def test_valid_traceability(self):
        tmp, root = self.make_repo()
        with tmp: self.assertTrue(audit(root)["ok"])

    def test_missing_artifact_detected(self):
        def mutate(root, trace):
            (root/"prompts/master.md").unlink()
            (root/"architecture/capability_traceability.json").write_text(json.dumps(trace))
        tmp, root = self.make_repo(mutate)
        with tmp: self.assertFalse(audit(root)["ok"])

    def test_unknown_behavior_case_detected(self):
        def mutate(root, trace):
            trace["capabilities"][0]["tests"]=["B99","tests/test_sample.py"]
            (root/"architecture/capability_traceability.json").write_text(json.dumps(trace))
        tmp, root = self.make_repo(mutate)
        with tmp: self.assertFalse(audit(root)["ok"])

    def test_unit_tested_requires_test_file(self):
        def mutate(root, trace):
            trace["capabilities"][0]["tests"]=["B01"]
            (root/"architecture/capability_traceability.json").write_text(json.dumps(trace))
        tmp, root = self.make_repo(mutate)
        with tmp: self.assertFalse(audit(root)["ok"])

    def test_test_reference_path_traversal_detected(self):
        def mutate(root, trace):
            trace["capabilities"][0]["tests"] = ["tests/../../outside.py"]
            (root/"architecture/capability_traceability.json").write_text(json.dumps(trace))
        tmp, root = self.make_repo(mutate)
        with tmp: self.assertFalse(audit(root)["ok"])

    @unittest.skipIf(os.name == "nt", "criação de symlink pode exigir privilégio no Windows")
    def test_artifact_symlink_escape_detected(self):
        def mutate(root, trace):
            outside = root.parent / "outside-prompt.md"
            outside.write_text("outside")
            (root/"prompts/escape.md").symlink_to(outside)
            trace["capabilities"][0]["artifacts"] = ["prompts/escape.md"]
            (root/"architecture/capability_traceability.json").write_text(json.dumps(trace))
        tmp, root = self.make_repo(mutate)
        with tmp: self.assertFalse(audit(root)["ok"])

    def test_invalid_mapping_confidence_detected(self):
        def mutate(root, trace):
            trace["capabilities"][0]["mapping_confidence"] = "certain"
            (root/"architecture/capability_traceability.json").write_text(json.dumps(trace))
        tmp, root = self.make_repo(mutate)
        with tmp: self.assertFalse(audit(root)["ok"])

    def test_unknown_state_detected(self):
        def mutate(root, trace):
            trace["capabilities"][0]["evidence_state"]="validated"
            (root/"architecture/capability_traceability.json").write_text(json.dumps(trace))
        tmp, root = self.make_repo(mutate)
        with tmp: self.assertFalse(audit(root)["ok"])

if __name__ == "__main__":
    unittest.main()
