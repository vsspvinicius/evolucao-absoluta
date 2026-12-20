"""Tests for V12.10 adapter runtime and independent verification."""
import tempfile
import unittest
from pathlib import Path

from scripts.adapter_contract import (
    AdapterContractRegistry, AdapterDescriptor, VerificationEvidence,
)
from scripts.adapter_runtime import AdapterRuntime
from scripts.execution_audit import ExecutionAuditStore


class FakeAdapter:
    def __init__(self, verify_error=False):
        self.executions = 0
        self.verifications = 0
        self.verify_error = verify_error

    def execute(self, context):
        self.executions += 1
        return {"resource": context["target"], "status": "read"}

    def verify(self, context, execution_result):
        self.verifications += 1
        if self.verify_error:
            raise OSError("verification unavailable")
        return VerificationEvidence(
            "evidence/receipt.json", "a" * 64,
            "independent-read-back", "test-host", "confirmed",
        )


def make_descriptor(**changes):
    values = dict(
        adapter_id="reader-v1", action="read",
        operations=("get",), input_types=("json",), risk_level="read_only",
        permissions=("resource:read",), reversible=False, timeout_seconds=3.0,
        idempotency_required=True, max_calls=2, rollback_supported=False,
        verification_method="independent-read-back", evidence_type="sha256_receipt",
    )
    values.update(changes)
    return AdapterDescriptor(**values)


class AdapterRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.audit = ExecutionAuditStore(Path(self.temp.name) / "audit.sqlite3")
        self.adapter = FakeAdapter()
        self.contracts = AdapterContractRegistry()
        self.contracts.register(make_descriptor(), self.adapter)
        self.contracts.freeze()
        self.request = {
            "action": "read", "operation": "get", "input_type": "json",
            "source_class": "user_authorized_instruction",
            "target": "service/item/7", "scope": "read item 7",
            "payload": {"fields": ["status"]}, "idempotency_key": "runtime-key-1",
        }

    def tearDown(self):
        self.temp.cleanup()

    def runtime(self, validator=lambda context, result, evidence: True, adapter=None):
        if adapter is not None:
            contracts = AdapterContractRegistry()
            contracts.register(make_descriptor(), adapter)
            contracts.freeze()
        else:
            contracts = self.contracts
        return AdapterRuntime(
            contracts=contracts, audit_store=self.audit,
            granted_permissions=("resource:read",), evidence_validator=validator,
        )

    def test_execute_requires_independent_verification(self):
        result = self.runtime().execute(self.request)
        self.assertEqual(result["status"], "VERIFIED")
        self.assertEqual(self.adapter.executions, 1)
        self.assertEqual(self.adapter.verifications, 1)
        self.assertEqual(self.audit.unresolved_executions()["status"], "CLEAN")

    def test_without_evidence_validator_execution_remains_pending(self):
        runtime = AdapterRuntime(
            contracts=self.contracts, audit_store=self.audit,
            granted_permissions=("resource:read",),
        )
        result = runtime.execute(self.request)
        self.assertEqual(result["status"], "RECONCILIATION_REQUIRED")
        self.assertEqual(self.audit.unresolved_executions()["status"], "RECONCILIATION_REQUIRED")

    def test_evidence_validator_false_does_not_mark_verified(self):
        result = self.runtime(validator=lambda *_: False).execute(self.request)
        self.assertEqual(result["status"], "RECONCILIATION_REQUIRED")
        self.assertEqual(self.audit.unresolved_executions()["status"], "RECONCILIATION_REQUIRED")

    def test_verification_exception_does_not_claim_success(self):
        adapter = FakeAdapter(verify_error=True)
        result = self.runtime(adapter=adapter).execute(self.request)
        self.assertEqual(result["status"], "RECONCILIATION_REQUIRED")
        self.assertEqual(self.audit.unresolved_executions()["status"], "RECONCILIATION_REQUIRED")

    def test_missing_capability_prevents_execution(self):
        runtime = AdapterRuntime(
            contracts=self.contracts, audit_store=self.audit,
            granted_permissions=(), evidence_validator=lambda *_: True,
        )
        result = runtime.execute(self.request)
        self.assertEqual(result["status"], "CAPABILITY_DENIED")
        self.assertEqual(self.adapter.executions, 0)

    def test_unlisted_operation_prevents_execution(self):
        result = self.runtime().execute({**self.request, "operation": "delete"})
        self.assertEqual(result["status"], "CAPABILITY_DENIED")
        self.assertEqual(self.adapter.executions, 0)

    def test_call_limit_is_enforced_in_runtime(self):
        runtime = self.runtime()
        first = runtime.execute(self.request)
        second = runtime.execute({**self.request, "idempotency_key": "runtime-key-2"})
        third = runtime.execute({**self.request, "idempotency_key": "runtime-key-3"})
        self.assertEqual(first["status"], "VERIFIED")
        self.assertEqual(second["status"], "VERIFIED")
        self.assertEqual(third["status"], "CALL_LIMIT_REACHED")
        self.assertEqual(self.adapter.executions, 2)

    def test_call_limit_survives_runtime_recreation(self):
        first_runtime = self.runtime()
        first = first_runtime.execute(self.request)
        second_runtime = self.runtime()
        second = second_runtime.execute({**self.request, "idempotency_key": "runtime-key-2"})
        third_runtime = self.runtime()
        third = third_runtime.execute({**self.request, "idempotency_key": "runtime-key-3"})
        self.assertEqual(first["status"], "VERIFIED")
        self.assertEqual(second["status"], "VERIFIED")
        self.assertEqual(third["status"], "CALL_LIMIT_REACHED")
        self.assertEqual(self.adapter.executions, 2)

    def test_duplicate_idempotency_key_never_executes_twice(self):
        runtime = self.runtime()
        first = runtime.execute(self.request)
        second = runtime.execute(self.request)
        self.assertEqual(first["status"], "VERIFIED")
        self.assertEqual(second["status"], "DUPLICATE_REQUEST")
        self.assertEqual(self.adapter.executions, 1)

    def test_gateway_still_requires_approval_for_sensitive_action(self):
        descriptor = make_descriptor(
            action="send_message", operations=("send",), risk_level="high",
            permissions=("message:send",), reversible=False,
        )
        adapter = FakeAdapter()
        contracts = AdapterContractRegistry()
        contracts.register(descriptor, adapter)
        contracts.freeze()
        runtime = AdapterRuntime(
            contracts=contracts, audit_store=self.audit,
            granted_permissions=("message:send",),
            evidence_validator=lambda *_: True,
        )
        request = {**self.request, "action": "send_message", "operation": "send",
                   "idempotency_key": "send-approval-test"}
        result = runtime.execute(request)
        self.assertEqual(result["status"], "APPROVAL_REQUIRED")
        self.assertEqual(adapter.executions, 0)


if __name__ == "__main__":
    unittest.main()
