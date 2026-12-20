"""Offline tests for the GitHub Actions evidence collector."""
import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
VERIFY_SPEC = importlib.util.spec_from_file_location(
    "verify_ci_evidence", ROOT / "scripts/verify_ci_evidence.py"
)
VERIFY = importlib.util.module_from_spec(VERIFY_SPEC)
sys.modules[VERIFY_SPEC.name] = VERIFY
VERIFY_SPEC.loader.exec_module(VERIFY)
COLLECT_SPEC = importlib.util.spec_from_file_location(
    "collect_ci_evidence", ROOT / "scripts/collect_ci_evidence.py"
)
COLLECT = importlib.util.module_from_spec(COLLECT_SPEC)
sys.modules[COLLECT_SPEC.name] = COLLECT
COLLECT_SPEC.loader.exec_module(COLLECT)


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.run = {
            "id": 456, "head_sha": "b" * 40, "event": "push",
            "head_branch": "main", "path": VERIFY.WORKFLOW_PATH,
            "status": "completed", "conclusion": "success",
            "html_url": "https://github.com/vsspvinicius/evolucao-absoluta/actions/runs/456",
        }
        self.jobs = [
            {"name": name, "status": "completed", "conclusion": "success"}
            for name in sorted(VERIFY.EXPECTED_JOBS)
        ]
        self.artifacts = [
            {"name": name, "id": index + 10, "expired": False,
             "workflow_run": {"id": 456},
             "digest": "sha256:" + format(index + 10, "064x")}
            for index, name in enumerate(sorted(VERIFY.EXPECTED_ARTIFACTS))
        ]

    def fake_request(self, url, token=None):
        if "/actions/runs?" in url:
            return {"workflow_runs": [self.run]}
        if url.endswith("/actions/runs/456"):
            return self.run
        if "/jobs?" in url:
            return {"jobs": self.jobs}
        if "/artifacts?" in url:
            return {"artifacts": self.artifacts}
        raise AssertionError("URL inesperada: " + url)

    @patch.object(COLLECT, "request_json")
    def test_collects_and_verifies_complete_matrix_by_commit(self, mocked):
        mocked.side_effect = self.fake_request
        bundle, report = COLLECT.collect_evidence(commit="b" * 40)
        self.assertEqual(report["status"], "CI_MATRIX_VERIFIED_NOT_VERSION_APPROVED")
        self.assertEqual(bundle["collection"]["jobs_collected"], 6)
        self.assertEqual(bundle["collection"]["artifacts_collected"], 6)

    @patch.object(COLLECT, "request_json")
    def test_collects_by_run_id(self, mocked):
        mocked.side_effect = self.fake_request
        bundle, _ = COLLECT.collect_evidence(run_id=456)
        self.assertEqual(bundle["run"]["id"], 456)

    @patch.object(COLLECT, "request_json")
    def test_rejects_pending_run(self, mocked):
        pending = dict(self.run, status="in_progress", conclusion=None)
        mocked.side_effect = lambda url, token=None: (
            pending if url.endswith("/456") else self.fake_request(url, token)
        )
        with self.assertRaises(COLLECT.GitHubAPIError):
            COLLECT.collect_evidence(run_id=456)

    @patch.object(COLLECT, "request_json")
    def test_rejects_wrong_workflow(self, mocked):
        wrong = dict(self.run, path=".github/workflows/other.yml")
        mocked.side_effect = lambda url, token=None: (
            wrong if url.endswith("/456") else self.fake_request(url, token)
        )
        with self.assertRaises(COLLECT.GitHubAPIError):
            COLLECT.collect_evidence(run_id=456)

    def test_rejects_invalid_commit(self):
        with self.assertRaises(ValueError):
            COLLECT.collect_evidence(commit="not-a-sha")

    def test_requires_exactly_one_selector(self):
        with self.assertRaises(ValueError):
            COLLECT.collect_evidence()
        with self.assertRaises(ValueError):
            COLLECT.collect_evidence(commit="b" * 40, run_id=456)

    @patch.object(COLLECT, "request_json")
    def test_rejects_missing_artifact_via_existing_verifier(self, mocked):
        self.artifacts.pop()
        mocked.side_effect = self.fake_request
        with self.assertRaises(ValueError):
            COLLECT.collect_evidence(run_id=456)


if __name__ == "__main__":
    unittest.main()
