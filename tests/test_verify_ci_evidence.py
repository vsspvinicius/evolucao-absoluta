"""Tests for strict GitHub Actions matrix evidence verification."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "verify_ci_evidence", ROOT / "scripts/verify_ci_evidence.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class CIEvidenceVerificationTests(unittest.TestCase):
    def setUp(self):
        self.bundle = {
            "schema_version": "1.0",
            "repository": MODULE.REPOSITORY,
            "run": {
                "id": 123, "head_sha": "a" * 40, "event": "push",
                "branch": "main", "workflow_path": MODULE.WORKFLOW_PATH,
                "status": "completed", "conclusion": "success"
            },
            "jobs": [
                {"name": name, "status": "completed", "conclusion": "success"}
                for name in sorted(MODULE.EXPECTED_JOBS)
            ],
            "artifacts": [
                {"name": name, "id": index + 1, "expired": False, "workflow_run_id": 123,
                 "digest": "sha256:" + format(index + 1, "064x")}
                for index, name in enumerate(sorted(MODULE.EXPECTED_ARTIFACTS))
            ]
        }

    def test_accepts_complete_successful_matrix_without_approving_release(self):
        result = MODULE.verify_evidence(self.bundle)
        self.assertEqual(result["status"], "CI_MATRIX_VERIFIED_NOT_VERSION_APPROVED")
        self.assertEqual(result["successful_jobs"], 6)
        self.assertEqual(result["artifacts"], 6)

    def test_rejects_incomplete_matrix(self):
        self.bundle["jobs"].pop()
        with self.assertRaises(ValueError):
            MODULE.verify_evidence(self.bundle)

    def test_rejects_failed_job(self):
        self.bundle["jobs"][0]["conclusion"] = "failure"
        with self.assertRaises(ValueError):
            MODULE.verify_evidence(self.bundle)

    def test_rejects_wrong_commit_sha(self):
        self.bundle["run"]["head_sha"] = "abc"
        with self.assertRaises(ValueError):
            MODULE.verify_evidence(self.bundle)

    def test_rejects_artifact_from_another_run(self):
        self.bundle["artifacts"][0]["workflow_run_id"] = 999
        with self.assertRaises(ValueError):
            MODULE.verify_evidence(self.bundle)

    def test_rejects_expired_artifact(self):
        self.bundle["artifacts"][0]["expired"] = True
        with self.assertRaises(ValueError):
            MODULE.verify_evidence(self.bundle)

    def test_rejects_missing_artifact_digest(self):
        self.bundle["artifacts"][0].pop("digest")
        with self.assertRaises(ValueError):
            MODULE.verify_evidence(self.bundle)

    def test_rejects_malformed_artifact_digest(self):
        self.bundle["artifacts"][0]["digest"] = "sha256:xyz"
        with self.assertRaises(ValueError):
            MODULE.verify_evidence(self.bundle)

    def test_rejects_duplicate_job_names(self):
        self.bundle["jobs"][1]["name"] = self.bundle["jobs"][0]["name"]
        with self.assertRaises(ValueError):
            MODULE.verify_evidence(self.bundle)


if __name__ == "__main__":
    unittest.main()
