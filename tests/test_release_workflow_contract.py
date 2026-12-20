"""Static contract tests for the tagged release workflow."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReleaseWorkflowContractTests(unittest.TestCase):
    def test_release_is_tag_triggered_and_not_branch_push_triggered(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn('tags:', workflow)
        self.assertIn('- "v*.*.*"', workflow)
        self.assertNotIn("branches:", workflow)

    def test_release_has_minimal_provenance_permissions(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn("contents: write", workflow)
        self.assertIn("id-token: write", workflow)
        self.assertIn("attestations: write", workflow)

    def test_release_verifies_and_attests_both_distribution_assets(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn("scripts/verify_distribution.py", workflow)
        self.assertIn("Require tag and manifest version to match", workflow)
        self.assertIn("actual.startswith(expected", workflow)
        self.assertIn("dist/manifest.json", workflow)
        self.assertIn("uses: actions/attest@v4", workflow)
        self.assertIn("dist/evolucao-absoluta-portable.zip", workflow)
        self.assertIn("dist/evolucao-absoluta-portable.zip.sha256", workflow)
        self.assertIn("gh release create", workflow)
        self.assertIn("--verify-tag", workflow)

    def test_quality_ci_covers_supported_operating_systems_and_python(self):
        workflow = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
        for os_name in ("ubuntu-latest", "windows-latest", "macos-latest"):
            self.assertIn(os_name, workflow)
        for python_version in ('"3.10"', '"3.13"'):
            self.assertIn(python_version, workflow)


if __name__ == "__main__":
    unittest.main()
