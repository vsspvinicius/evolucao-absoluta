"""Tests for the persistent append-only execution audit store."""
import sqlite3
import tempfile
import unittest
from contextlib import closing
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
        self.store.append("execution_started", "corr-1", {"action": "read"})
        self.store.append("executed", "corr-1", {"result_sha256": "a" * 64})
        report = self.store.verify()
        self.assertEqual(report["status"], "CLEAN")
        self.assertEqual(report["event_count"], 3)

    def test_idempotency_key_cannot_be_reused_for_new_request(self):
        self.store.append("requested", "corr-1", {"action": "send_message"}, "idem-1")
        with self.assertRaises(DuplicateIdempotencyKey):
            self.store.append("requested", "corr-2", {"action": "send_message"}, "idem-1")

    def test_started_operation_is_pending_until_independently_verified(self):
        self.store.append("requested", "corr-pending", {"action": "send_message"}, "idem-pending")
        self.store.append("execution_started", "corr-pending", {"action": "send_message"})
        report = self.store.unresolved_executions()
        self.assertEqual(report["status"], "RECONCILIATION_REQUIRED")
        self.assertEqual(report["pending_count"], 1)
        self.store.append("verified", "corr-pending", {"evidence_reference": "receipts/item-1.json", "evidence_sha256": "c" * 64, "verification_method": "read-after-write", "verifier": "trusted-runtime"})
        self.assertEqual(self.store.unresolved_executions()["status"], "CLEAN")

    def test_adapter_return_without_external_verification_remains_pending(self):
        self.store.append("requested", "corr-returned", {"action": "external_reversible"}, "idem-returned")
        self.store.append("execution_started", "corr-returned", {"action": "external_reversible"})
        self.store.append("executed", "corr-returned", {"result_sha256": "d" * 64})
        report = self.store.unresolved_executions()
        self.assertEqual(report["items"][0]["state"], "ADAPTER_RETURNED_UNVERIFIED")

    def test_idempotency_key_is_not_stored_in_plaintext(self):
        self.store.append("requested", "corr-private", {"action": "read"}, "secret-idempotency-value")
        with closing(sqlite3.connect(self.store.path)) as connection:
            stored = connection.execute("SELECT idempotency_key FROM audit_events WHERE sequence=1").fetchone()[0]
        self.assertNotEqual(stored, "secret-idempotency-value")
        self.assertEqual(len(stored), 64)

    def test_execution_started_cannot_be_duplicated(self):
        self.store.append("requested", "corr-state", {"action": "write"}, "idem-state")
        self.store.append("execution_started", "corr-state", {"action": "write"})
        with self.assertRaises(ValueError):
            self.store.append("execution_started", "corr-state", {"action": "write"})

    def test_executed_requires_execution_started(self):
        self.store.append("requested", "corr-no-start", {"action": "write"}, "idem-no-start")
        with self.assertRaises(ValueError):
            self.store.append("executed", "corr-no-start", {"result_sha256": "a" * 64})

    def test_verified_and_not_executed_are_mutually_exclusive(self):
        self.store.append("requested", "corr-terminal", {"action": "write"}, "idem-terminal")
        self.store.append("execution_started", "corr-terminal", {"action": "write"})
        claim = self.store.claim_reconciliation("corr-terminal", owner_id="test-worker")
        self.store.append("reconciled_not_executed", "corr-terminal", {
            "observation_reference": "query/1",
            "verification_method": "destination-query",
            "verifier": "trusted-host",
            "retry_authorized": False,
        }, lease_claim=claim)
        with self.assertRaises(ValueError):
            self.store.append("verified", "corr-terminal", {
                "evidence_reference": "receipt.json",
                "evidence_sha256": "f" * 64,
                "verification_method": "destination-query",
                "verifier": "trusted-host",
            })

    def test_verified_event_requires_prior_execution_started(self):
        with self.assertRaises(ValueError):
            self.store.append("verified", "corr-not-started", {
                "evidence_reference": "receipts/item.json",
                "evidence_sha256": "e" * 64,
                "verification_method": "read-after-write",
                "verifier": "trusted-runtime",
            })

    def test_verified_event_requires_independent_evidence_metadata(self):
        with self.assertRaises(ValueError):
            self.store.append("verified", "corr-invalid", {"evidence_sha256": "c" * 64})

    def test_update_and_delete_are_rejected(self):
        self.store.append("requested", "corr-1", {"action": "read"}, "idem-1")
        with closing(sqlite3.connect(self.store.path)) as connection:
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("UPDATE audit_events SET event_type='changed' WHERE sequence=1")
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("DELETE FROM audit_events WHERE sequence=1")

    def test_tampering_is_detected(self):
        self.store.append("requested", "corr-1", {"action": "read"}, "idem-1")
        with closing(sqlite3.connect(self.store.path)) as connection:
            connection.execute("DROP TRIGGER audit_events_no_update")
            connection.execute("UPDATE audit_events SET payload_json='{}' WHERE sequence=1")
            connection.commit()
        self.assertEqual(self.store.verify()["status"], "BLOCKED")
        self.assertEqual(self.store.unresolved_executions()["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
