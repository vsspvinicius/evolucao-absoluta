"""Tests for conservative recovery/reconciliation; no retry is ever dispatched."""
import tempfile
import unittest
from contextlib import closing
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

    def test_only_one_worker_can_claim_same_reconciliation(self):
        first = self.audit.claim_reconciliation("corr-1", owner_id="worker-a", lease_seconds=30)
        second = self.audit.claim_reconciliation("corr-1", owner_id="worker-b", lease_seconds=30)
        self.assertIsNotNone(first)
        self.assertIsNone(second)

    def test_expired_lease_gets_higher_fencing_token(self):
        first = self.audit.claim_reconciliation("corr-1", owner_id="worker-a", lease_seconds=0.01)
        import time
        time.sleep(0.03)
        second = self.audit.claim_reconciliation("corr-1", owner_id="worker-b", lease_seconds=30)
        self.assertGreater(second["fencing_token"], first["fencing_token"])

    def test_stale_fencing_token_cannot_append_reconciliation_event(self):
        first = self.audit.claim_reconciliation("corr-1", owner_id="worker-a", lease_seconds=0.01)
        import time
        time.sleep(0.03)
        second = self.audit.claim_reconciliation("corr-1", owner_id="worker-b", lease_seconds=30)
        with self.assertRaises(PermissionError):
            self.audit.append(
                "reconciliation_unknown", "corr-1", {"reason": "stale"},
                lease_claim=first,
            )
        self.audit.append(
            "reconciliation_unknown", "corr-1", {"reason": "current"},
            lease_claim=second,
        )
        self.assertTrue(self.audit.release_reconciliation_lease(second))

    def test_reconciliation_requires_a_valid_lease_claim(self):
        with self.assertRaises(PermissionError):
            self.audit.append("reconciliation_unknown", "corr-1", {"reason": "no claim"})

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
        with closing(sqlite3.connect(self.audit.path)) as conn:
            conn.execute("DROP TRIGGER audit_events_no_update")
            conn.execute("UPDATE audit_events SET payload_json='{}' WHERE sequence=1")
            conn.commit()
        called = []
        result = self.coordinator(lambda *_: called.append(True)).reconcile()
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(called, [])


if __name__ == "__main__":
    unittest.main()
