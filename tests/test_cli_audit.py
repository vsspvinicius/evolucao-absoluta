"""Tests for the portable execution-audit CLI command."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.execution_audit import ExecutionAuditStore

ROOT = Path(__file__).resolve().parents[1]


class AuditCliTests(unittest.TestCase):
    def test_ea_audit_pending_reports_unverified_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "audit.sqlite3"
            store = ExecutionAuditStore(database)
            store.append("requested", "corr-pending-cli", {"action": "send_message"}, "idem-pending-cli")
            store.append("execution_started", "corr-pending-cli", {"action": "send_message"})
            result = subprocess.run(
                [sys.executable, "ea.py", "audit-pending", str(database)],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn('"status": "RECONCILIATION_REQUIRED"', result.stdout)
            self.assertIn("corr-pending-cli", result.stdout)

    def test_ea_audit_verify_returns_success_for_clean_database(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "audit.sqlite3"
            store = ExecutionAuditStore(database)
            store.append("requested", "corr-cli", {"action": "read"}, "idem-cli")
            result = subprocess.run(
                [sys.executable, "ea.py", "audit-verify", str(database)],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertIn('"status": "CLEAN"', result.stdout)


if __name__ == "__main__":
    unittest.main()
