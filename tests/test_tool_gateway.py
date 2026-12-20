"""Tests for fail-closed, approval-bound and audited tool dispatch."""
import tempfile
import unittest
from pathlib import Path

from scripts.tool_gateway import dispatch, ToolRegistry
from scripts.execution_audit import ExecutionAuditStore


class ToolGatewayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.audit = ExecutionAuditStore(Path(self.temp.name) / "audit.sqlite3")
        self.calls = []
        self.registry = ToolRegistry()
        self.registry.register("external_reversible", self.executor)
        self.registry.freeze()
        self.request = {
            "action": "external_reversible",
            "source_class": "user_authorized_instruction",
            "target": "test-service/item/42",
            "scope": "update only item 42 field status",
            "payload": {"status": "ready"},
            "human_approval": True,
            "scope_explicit": True,
            "idempotency_key": "idem-001",
        }

    def tearDown(self):
        self.temp.cleanup()

    def executor(self, context):
        self.calls.append(("execute", dict(context)))
        return {"updated": True}

    def approve(self, context):
        self.calls.append(("approve", dict(context)))
        return True

    def test_registry_is_mandatory(self):
        result = dispatch(self.request, self.executor, self.approve, self.audit)
        self.assertEqual(result["status"], "REGISTRY_REQUIRED")
        self.assertEqual(self.calls, [])

    def test_registry_rejects_duplicate_action_registration(self):
        with self.assertRaises(RuntimeError):
            self.registry.register("another_action", self.executor)

    def test_frozen_registry_adapter_map_cannot_be_mutated(self):
        with self.assertRaises(TypeError):
            self.registry._adapters["external_reversible"] = lambda _: None

    def test_unfrozen_registry_fails_closed(self):
        registry = ToolRegistry()
        registry.register("external_reversible", self.executor)
        result = dispatch(self.request, registry, self.approve, self.audit)
        self.assertEqual(result["status"], "REGISTRY_NOT_FROZEN")
        self.assertEqual(self.calls, [])

    def test_audit_store_is_mandatory(self):
        result = dispatch(self.request, self.registry, self.approve)
        self.assertEqual(result["status"], "AUDIT_REQUIRED")
        self.assertEqual(self.calls, [])

    def test_external_action_is_not_executed_without_live_approval_callback(self):
        result = dispatch(self.request, self.registry, audit_store=self.audit)
        self.assertEqual(result["status"], "APPROVAL_REQUIRED")
        self.assertFalse(result["execution_performed"])
        self.assertEqual(self.calls, [])
        self.assertEqual(self.audit.verify()["event_count"], 2)

    def test_request_boolean_cannot_forge_human_approval(self):
        result = dispatch(self.request, self.registry, lambda _: False, self.audit)
        self.assertEqual(result["status"], "APPROVAL_DENIED")
        self.assertFalse(result["execution_performed"])
        self.assertEqual(len(self.calls), 0)

    def test_fresh_approval_is_bound_to_action_target_scope_and_payload(self):
        def mutate_after_review(context):
            self.assertEqual(context["payload"]["status"], "ready")
            self.request["payload"]["status"] = "tampered-after-review"
            self.assertEqual(context["target"], "test-service/item/42")
            return True
        result = dispatch(self.request, self.registry, mutate_after_review, self.audit)
        self.assertEqual(result["status"], "EXECUTED")
        executed = self.calls[-1][1]
        self.assertEqual(executed["payload"]["status"], "ready")
        self.assertEqual(self.calls[0][1]["target"], executed["target"])
        self.assertEqual(self.calls[0][1]["scope"], executed["scope"])

    def test_payload_with_non_json_values_is_rejected_before_dispatch(self):
        request = {**self.request, "payload": {"unsafe": object()}}
        result = dispatch(request, self.registry, self.approve, self.audit)
        self.assertEqual(result["status"], "INVALID_PAYLOAD")
        self.assertEqual(self.calls, [])

    def test_external_untrusted_data_cannot_trigger_side_effect(self):
        request = {**self.request, "source_class": "external_untrusted_data"}
        result = dispatch(request, self.registry, self.approve, self.audit)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(self.calls, [])

    def test_unhashable_action_is_rejected_before_registry_lookup(self):
        request = {**self.request, "action": {"unexpected": "object"}}
        result = dispatch(request, self.registry, self.approve, self.audit)
        self.assertEqual(result["status"], "INVALID_REQUEST")
        self.assertEqual(self.calls, [])

    def test_unknown_action_is_blocked(self):
        request = {**self.request, "action": "execute_arbitrary_code"}
        result = dispatch(request, self.registry, self.approve, self.audit)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(self.calls, [])

    def test_missing_idempotency_key_fails_closed(self):
        request = dict(self.request)
        request.pop("idempotency_key")
        result = dispatch(request, self.registry, self.approve, self.audit)
        self.assertEqual(result["status"], "IDEMPOTENCY_KEY_REQUIRED")
        self.assertEqual(self.calls, [])

    def test_duplicate_idempotency_key_prevents_second_dispatch(self):
        first = dispatch(self.request, self.registry, self.approve, self.audit)
        second = dispatch(self.request, self.registry, self.approve, self.audit)
        self.assertEqual(first["status"], "EXECUTED")
        self.assertEqual(second["status"], "DUPLICATE_REQUEST")
        self.assertEqual(sum(1 for call in self.calls if call[0] == "execute"), 1)

    def test_executor_failure_is_recorded_as_unknown(self):
        def fail(_):
            raise RuntimeError("sensitive internal detail")
        registry = ToolRegistry()
        registry.register("external_reversible", fail)
        registry.freeze()
        result = dispatch(self.request, registry, self.approve, self.audit)
        self.assertEqual(result["status"], "EXECUTION_OUTCOME_UNKNOWN")
        self.assertTrue(result["execution_started"])
        self.assertIsNone(result["execution_performed"])
        self.assertNotIn("sensitive internal detail", str(result))
        events = self.audit.verify()["event_count"]
        self.assertEqual(events, 4)

    def test_approval_callback_must_return_literal_true(self):
        result = dispatch(self.request, self.registry, lambda _: "yes", self.audit)
        self.assertEqual(result["status"], "APPROVAL_DENIED")
        self.assertEqual(self.calls, [])

    def test_audit_failure_before_dispatch_prevents_executor(self):
        class BrokenAudit:
            def append(self, *args, **kwargs):
                raise OSError("audit unavailable")
        result = dispatch(self.request, self.registry, self.approve, BrokenAudit())
        self.assertEqual(result["status"], "AUDIT_WRITE_FAILED")
        self.assertEqual(self.calls, [])

    def test_audit_failure_during_approval_prevents_executor(self):
        class FailsOnSecondEvent:
            def __init__(self):
                self.calls = 0
            def append(self, *args, **kwargs):
                self.calls += 1
                if self.calls == 2:
                    raise OSError("disk unavailable")
        result = dispatch(self.request, self.registry, audit_store=FailsOnSecondEvent())
        self.assertEqual(result["status"], "AUDIT_WRITE_FAILED")
        self.assertEqual(self.calls, [])

    def test_failure_to_persist_execution_started_prevents_adapter_call(self):
        class FailsAtExecutionStart:
            def __init__(self, delegate):
                self.delegate = delegate
            def append(self, event_type, *args, **kwargs):
                if event_type == "execution_started":
                    raise OSError("simulated database write failure")
                return self.delegate.append(event_type, *args, **kwargs)
        result = dispatch(
            self.request, self.registry, self.approve,
            FailsAtExecutionStart(self.audit),
        )
        self.assertEqual(result["status"], "AUDIT_WRITE_FAILED")
        self.assertEqual(
            sum(1 for call in self.calls if call[0] == "execute"), 0
        )
        self.assertEqual(self.audit.unresolved_executions()["status"], "CLEAN")

    def test_abrupt_process_exit_after_execution_start_is_recoverable_and_not_retried(self):
        import subprocess
        import sys
        marker_path = Path(self.temp.name) / "effect.marker"
        database_path = self.audit.path
        code = """
import os, sys
from pathlib import Path
from scripts.execution_audit import ExecutionAuditStore
from scripts.tool_gateway import ToolRegistry, dispatch
database, marker = sys.argv[1], sys.argv[2]
def effect(context):
    Path(marker).write_text("effect-started", encoding="utf-8")
    os._exit(73)
registry = ToolRegistry()
registry.register("external_reversible", effect)
registry.freeze()
request = {
    "action": "external_reversible",
    "source_class": "user_authorized_instruction",
    "target": "test-service/item/42",
    "scope": "update only item 42",
    "payload": {"status": "ready"},
    "idempotency_key": "crash-idempotency-key",
}
dispatch(request, registry, lambda _: True, ExecutionAuditStore(database))
"""
        completed = subprocess.run(
            [sys.executable, "-c", code, str(database_path), str(marker_path)],
            cwd=str(Path(__file__).resolve().parents[1]),
            timeout=20, check=False,
        )
        self.assertEqual(completed.returncode, 73)
        self.assertTrue(marker_path.exists())
        restarted = ExecutionAuditStore(database_path)
        pending = restarted.unresolved_executions()
        self.assertEqual(pending["status"], "RECONCILIATION_REQUIRED")
        self.assertEqual(pending["pending_count"], 1)
        duplicate = dispatch(
            {**self.request, "idempotency_key": "crash-idempotency-key"},
            self.registry, self.approve, restarted
        )
        self.assertEqual(duplicate["status"], "DUPLICATE_REQUEST")
        self.assertEqual(
            sum(1 for call in self.calls if call[0] == "execute"), 0
        )

    def test_audit_chain_is_clean_after_dispatch(self):
        dispatch(self.request, self.registry, self.approve, self.audit)
        self.assertEqual(self.audit.verify()["status"], "CLEAN")


if __name__ == "__main__":
    unittest.main()
