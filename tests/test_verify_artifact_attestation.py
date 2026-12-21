"""Offline tests for cryptographic attestation verification policy."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.verify_artifact_attestation import (
    AttestationVerificationError,
    verify_artifact_attestations,
)


class AttestationVerifierTests(unittest.TestCase):
    def fake_runner(self, version="gh version 2.102.0 (2026-09-30)", verify_code=0):
        calls = []

        def runner(command, **kwargs):
            calls.append(command)
            if command == ["gh", "version"]:
                return subprocess.CompletedProcess(command, 0, version, "")
            return subprocess.CompletedProcess(
                command, verify_code,
                '{"verificationResult": "ok"}' if verify_code == 0 else "",
                "" if verify_code == 0 else "verification failed",
            )
        return runner, calls

    def test_accepts_verified_attestation_with_exact_identity_arguments(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "report.json"
            file.write_text('{"status":"example"}', encoding="utf-8")
            runner, calls = self.fake_runner()
            report = verify_artifact_attestations([file], run=runner)
            self.assertEqual(report["status"], "ATTESTATIONS_VERIFIED")
            self.assertEqual(report["verified_artifacts"][0]["status"], "VERIFIED")
            self.assertIn("--signer-workflow", calls[1])
            self.assertIn("--source-ref", calls[1])
            self.assertIn("--repo", calls[1])
            self.assertEqual(len(calls), 2)

    def test_verifies_every_report_in_the_bundle(self):
        with tempfile.TemporaryDirectory() as folder:
            files = []
            for index in range(4):
                path = Path(folder) / f"report-{index}.json"
                path.write_text("{}", encoding="utf-8")
                files.append(path)
            runner, calls = self.fake_runner()
            report = verify_artifact_attestations(files, run=runner)
            self.assertEqual(len(report["verified_artifacts"]), 4)
            self.assertEqual(len(calls), 5)
            self.assertEqual([Path(call[3]).name for call in calls[1:]], [p.name for p in files])

    def test_rejects_cli_older_than_security_floor(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "report.json"
            file.write_text("{}", encoding="utf-8")
            runner, _ = self.fake_runner(version="gh version 2.101.0")
            with self.assertRaises(AttestationVerificationError):
                verify_artifact_attestations([file], run=runner)

    def test_rejects_failed_signature_or_identity_check(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "report.json"
            file.write_text("{}", encoding="utf-8")
            runner, _ = self.fake_runner(verify_code=1)
            with self.assertRaises(AttestationVerificationError):
                verify_artifact_attestations([file], run=runner)

    def test_rejects_missing_artifact(self):
        with tempfile.TemporaryDirectory() as folder:
            runner, _ = self.fake_runner()
            with self.assertRaises(AttestationVerificationError):
                verify_artifact_attestations(
                    [Path(folder) / "missing.json"], run=runner
                )

    def test_rejects_unparseable_cli_version(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "report.json"
            file.write_text("{}", encoding="utf-8")
            runner, _ = self.fake_runner(version="unknown")
            with self.assertRaises(AttestationVerificationError):
                verify_artifact_attestations([file], run=runner)


if __name__ == "__main__":
    unittest.main()
