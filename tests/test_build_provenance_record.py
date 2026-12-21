"""Tests for per-run CI provenance records."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("record", ROOT / "scripts/build_provenance_record.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ProvenanceRecordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.evidence_file = Path(self.tmp.name) / "evidence.json"
        self.verification_file = Path(self.tmp.name) / "verification.json"
        self.evidence_file.write_text('{"evidence":true}', encoding="utf-8")
        self.verification_file.write_text('{"verified":true}', encoding="utf-8")
        self.evidence = {
            "repository": MODULE.REPOSITORY,
            "run": {"id": 99, "head_sha": "a" * 40, "workflow_path": ".github/workflows/validate.yml",
                    "branch": "main", "event": "push", "created_at": "2026-12-20T00:00:00Z"},
            "collection": {"run_html_url": "https://github.com/example/run/99"},
            "artifacts": [{"name": f"artifact-{i}", "id": i, "digest": "sha256:" + format(i, "064x"),
                           "workflow_run_id": 99, "expired": False} for i in range(1, 7)]
        }
        self.verification = {"repository": MODULE.REPOSITORY, "status": MODULE.VERIFIED,
                             "run_id": 99, "commit_sha": "a" * 40,
                             "successful_jobs": 6, "expected_jobs": 6}

    def tearDown(self):
        self.tmp.cleanup()

    def build(self):
        return MODULE.build_record(self.evidence, self.verification, self.evidence_file, self.verification_file)

    def test_records_artifact_digests_and_report_hashes(self):
        record = self.build()
        self.assertEqual(record["status"], "PROVENANCE_RECORDED_NOT_RELEASE_APPROVED")
        self.assertEqual(len(record["artifacts"]), 6)
        self.assertEqual(record["reports"][0]["sha256"], MODULE.file_hash(self.evidence_file))

    def test_records_verified_archive_report(self):
        archive_file = Path(self.tmp.name) / "archives.json"
        archive_file.write_text('{"archives":true}', encoding="utf-8")
        archive = {"status":"ARTIFACT_ARCHIVES_VERIFIED","repository":MODULE.REPOSITORY,"run_id":99,"commit_sha":"a"*40,
                   "verified_artifacts":[{"artifact_id":i,"sha256":"sha256:"+format(i,"064x")} for i in range(1,7)]}
        record = MODULE.build_record(self.evidence,self.verification,self.evidence_file,self.verification_file,archive,archive_file)
        self.assertEqual(record["artifact_archive_verification"]["status"],"ARTIFACT_ARCHIVES_VERIFIED")
        self.assertEqual(len(record["reports"]),3)

    def test_rejects_archive_report_from_other_run(self):
        archive_file = Path(self.tmp.name) / "archives.json"
        archive_file.write_text("{}", encoding="utf-8")
        archive = {"status":"ARTIFACT_ARCHIVES_VERIFIED","repository":MODULE.REPOSITORY,"run_id":100,"commit_sha":"a"*40,
                   "verified_artifacts":[{"artifact_id":i,"sha256":"sha256:"+format(i,"064x")} for i in range(1,7)]}
        with self.assertRaises(ValueError):
            MODULE.build_record(self.evidence,self.verification,self.evidence_file,self.verification_file,archive,archive_file)

    def test_rejects_archive_digest_mismatch(self):
        archive_file = Path(self.tmp.name) / "archives.json"
        archive_file.write_text("{}", encoding="utf-8")
        archive = {"status":"ARTIFACT_ARCHIVES_VERIFIED","repository":MODULE.REPOSITORY,"run_id":99,"commit_sha":"a"*40,
                   "verified_artifacts":[{"artifact_id":i,"sha256":"sha256:"+format(i+10,"064x")} for i in range(1,7)]}
        with self.assertRaises(ValueError):
            MODULE.build_record(self.evidence,self.verification,self.evidence_file,self.verification_file,archive,archive_file)

    def test_rejects_boolean_archive_artifact_id(self):
        archive_file = Path(self.tmp.name) / "archives.json"
        archive_file.write_text("{}", encoding="utf-8")
        archive = {"status":"ARTIFACT_ARCHIVES_VERIFIED","repository":MODULE.REPOSITORY,"run_id":99,"commit_sha":"a"*40,
                   "verified_artifacts":[{"artifact_id":i,"sha256":"sha256:"+format(i,"064x")} for i in range(1,7)]}
        archive["verified_artifacts"][0]["artifact_id"] = True
        with self.assertRaises(ValueError):
            MODULE.build_record(self.evidence,self.verification,self.evidence_file,self.verification_file,archive,archive_file)

    def test_rejects_malformed_archive_digest(self):
        archive_file = Path(self.tmp.name) / "archives.json"
        archive_file.write_text("{}", encoding="utf-8")
        archive = {"status":"ARTIFACT_ARCHIVES_VERIFIED","repository":MODULE.REPOSITORY,"run_id":99,"commit_sha":"a"*40,
                   "verified_artifacts":[{"artifact_id":i,"sha256":"sha256:"+format(i,"064x")} for i in range(1,7)]}
        archive["verified_artifacts"][0]["sha256"] = "not-a-digest"
        with self.assertRaises(ValueError):
            MODULE.build_record(self.evidence,self.verification,self.evidence_file,self.verification_file,archive,archive_file)

    def test_rejects_mismatched_commit(self):
        self.verification["commit_sha"] = "b" * 40
        with self.assertRaises(ValueError):
            self.build()

    def test_rejects_missing_digest(self):
        self.evidence["artifacts"][0].pop("digest")
        with self.assertRaises(ValueError):
            self.build()

    def test_rejects_artifact_from_other_run(self):
        self.evidence["artifacts"][0]["workflow_run_id"] = 100
        with self.assertRaises(ValueError):
            self.build()

    def test_rejects_duplicate_artifact_id(self):
        self.evidence["artifacts"][1]["id"] = self.evidence["artifacts"][0]["id"]
        with self.assertRaises(ValueError):
            self.build()

    def test_rejects_unverified_matrix(self):
        self.verification["status"] = "FAILED"
        with self.assertRaises(ValueError):
            self.build()


if __name__ == "__main__":
    unittest.main()
