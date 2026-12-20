"""Tests for the persistent append-only execution audit store."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from scripts.execution_audit import DuplicateIdempotencyKey, ExecutionAuditStore


class ExecutionAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = ExecutionAuditStore(Path(self.temp.name) / "audit.sqlite3")

    def tearDown(self):
        self.temp.cleanup()

    def test_append_and_verify_chain(self):
        self.store.append("requested", "corr-1", {"action": "read"}, "idem-1")
        self.store.append("executed", "corr-1", {"result_sha256": "a" * 64})
        report = self.store.verify()
        self.assertEqual(report["status"], "CLEAN")
        self.assertEqual(report["event_count"], 2)

    def test_idempotency_key_cannot_be_reused_for_new_request(self):
        self.store.append("requested", "corr-1", {"action": "send_message"}, "idem-1")
        with self.assertRaises(DuplicateIdempotencyKey):
            self.store.append("requested", "corr-2", {"action": "send_message"}, "idem-1")

    def test_update_and_delete_are_rejected(self):
        self.store.append("requested", "corr-1", {"action": "read"}, "idem-1")
        with sqlite3.connect(self.store.path) as connection:
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("UPDATE audit_events SET event_type='changed' WHERE sequence=1")
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("DELETE FROM audit_events WHERE sequence=1")

    def test_tampering_is_detected(self):
        self.store.append("requested", "corr-1", {"action": "read"}, "idem-1")
        with sqlite3.connect(self.store.path) as connection:
            connection.execute("DROP TRIGGER audit_events_no_update")
            connection.execute("UPDATE audit_events SET payload_json='{}' WHERE sequence=1")
        self.assertEqual(self.store.verify()["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
