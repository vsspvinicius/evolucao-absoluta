"""Static safety contract for the post-run CI evidence workflow."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/ci-evidence.yml"


class CIEvidenceWorkflowContractTests(unittest.TestCase):
    def test_uses_workflow_run_completed_event(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("workflow_run:", text)
        self.assertIn('workflows: ["Repository checks"]', text)
        self.assertIn("types: [completed]", text)

    def test_restricts_collection_to_successful_main_push_from_same_repository(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        for guard in (
            "conclusion == 'success'",
            "event == 'push'",
            "head_branch == 'main'",
            "head_repository.full_name == github.repository",
            "path == '.github/workflows/validate.yml'",
        ):
            self.assertIn(guard, text)

    def test_uses_read_only_api_permissions_and_exact_validated_commit(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("actions: read", text)
        self.assertIn("contents: read", text)
        self.assertIn("ref: ${{ github.event.workflow_run.head_sha }}", text)
        self.assertIn("persist-credentials: false", text)
        self.assertIn("GITHUB_TOKEN: ${{ github.token }}", text)

    def test_runs_collector_and_independent_verifier_then_uploads_reports(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("scripts/collect_ci_evidence.py", text)
        self.assertIn("scripts/verify_ci_evidence.py", text)
        self.assertIn("dist/ci-evidence.json", text)
        self.assertIn("dist/ci-verification.json", text)
        self.assertIn("actions/upload-artifact@v4", text)
        self.assertIn("if-no-files-found: error", text)


if __name__ == "__main__":
    unittest.main()
