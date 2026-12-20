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

    def test_checks_out_trusted_default_branch_not_triggering_commit(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("ref: ${{ github.event.repository.default_branch }}", text)
        self.assertNotIn("ref: ${{ github.event.workflow_run.head_sha }}", text)
        self.assertIn("persist-credentials: false", text)

    def test_uses_minimum_permissions_required_for_attestation(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        for permission in (
            "actions: read", "contents: read", "id-token: write",
            "attestations: write", "artifact-metadata: write",
        ):
            self.assertIn(permission, text)

    def test_collects_verifies_attests_and_uploads_reports(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        for required in (
            "scripts/collect_ci_evidence.py", "scripts/verify_artifact_archives.py",
            "scripts/verify_ci_evidence.py",
            "scripts/verify_artifact_attestation.py",
            "actions/attest@v4",
            "dist/ci-evidence.json",
            "dist/ci-verification.json", "dist/artifact-digest-verification.json",
            "dist/attestation-verification.json",
            "actions/upload-artifact@v4",
            "if-no-files-found: error",
        ):
            self.assertIn(required, text)
        self.assertIn("GH_TOKEN: ${{ github.token }}", text)


if __name__ == "__main__":
    unittest.main()
