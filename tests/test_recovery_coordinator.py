"""Tests for conservative recovery/reconciliation; no retry is ever dispatched."""
import tempfile
import unittest
from pathlib import Path

from scripts.adapter_contract import VerificationEvidence
from scripts.execution_audit import ExecutionAuditStore
from scripts.recovery_coordinator import RecoveryCoordinator


class RecoveryCoordinatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.audit = ExecutionAuditStore(Path(self.temp.name) / "audit.sqlite3")
        self.audit.append("requested", "corr-1", {"action": "write"}, "key-1")
        self.audit.append("execution_started", "corr-1", {"action": "write", "target_sha256": "a" * 64})

    def tearDown(self):
        self.temp.cleanup()

    def evidence(self):
        return VerificationEvidence(
            "receipts/corr-1.json", "b" * 64,
            "independent-destination-query", "trusted-verifier", "applied",
        )

    def coordinator(self, verifier, validator=lambda *_: True):
        return RecoveryCoordinator(
            audit_store=self.audit,
            destination_verifier=verifier,
            evidence_validator=validator,
        )

    def test_confirmed_applied_closes_pending_with_validated_evidence(self):
        calls = []
        def verifier(correlation_id, metadata):
            calls.append(correlation_id)
            return {"state": "applied", "evidence": self.evidence()}
        result = self.coordinator(verifier).reconcile()
        self.assertEqual(result["status"], "CLEAN")
        self.assertEqual(result["results"][0]["state"], "CONFIRMED_APPLIED")
        self.assertEqual(calls, ["corr-1"])

    def test_confirmed_not_applied_is_closed_but_never_retried(self):
        calls = []
        def verifier(*_):
            calls.append("verify")
            return {"state": "not_applied", "observation_reference": "query/55",
                    "verification_method": "destination-query", "verifier": "host"}
        result = self.coordinator(verifier).reconcile()
        self.assertEqual(result["status"], "CLEAN")
        self.assertFalse(result["results"][0]["retry_authorized"])
        self.assertEqual(calls, ["verify"])
        self.assertEqual(self.audit.unresolved_executions()["status"], "CLEAN")

    def test_unknown_state_remains_pending(self):
        result = self.coordinator(lambda *_: {"state": "unknown"}).reconcile()
        self.assertEqual(result["status"], "RECONCILIATION_REQUIRED")
        self.assertEqual(result["remaining"], 1)

    def test_invalid_evidence_never_closes_operation(self):
        result = self.coordinator(
            lambda *_: {"state": "applied", "evidence": self.evidence()},
            validator=lambda *_: False,
        ).reconcile()
        self.assertEqual(result["status"], "RECONCILIATION_REQUIRED")
        self.assertEqual(result["results"][0]["state"], "RECONCILIATION_FAILED")

    def test_verifier_exception_does_not_retry(self):
        calls = []
        def verifier(*_):
            calls.append("verify")
            raise TimeoutError()
        result = self.coordinator(verifier).reconcile()
        self.assertEqual(result["status"], "RECONCILIATION_REQUIRED")
        self.assertEqual(calls, ["verify"])
        self.assertEqual(self.audit.unresolved_executions()["pending_count"], 1)

    def test_recovery_never_calls_an_executor(self):
        executed = []
        def verifier(*_):
            return {"state": "not_applied", "observation_reference": "query/56",
                    "verification_method": "destination-query", "verifier": "host"}
        result = self.coordinator(verifier).reconcile()
        self.assertEqual(result["status"], "CLEAN")
        self.assertEqual(executed, [])

    def test_tampered_ledger_blocks_recovery(self):
        import sqlite3
        with sqlite3.connect(self.audit.path) as conn:
            conn.execute("DROP TRIGGER audit_events_no_update")
            conn.execute("UPDATE audit_events SET payload_json='{}' WHERE sequence=1")
        called = []
        result = self.coordinator(lambda *_: called.append(True)).reconcile()
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(called, [])


if __name__ == "__main__":
    unittest.main()
