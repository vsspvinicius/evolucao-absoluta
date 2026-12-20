"""Tests for V12.10 adapter contracts and capability registry."""
import unittest

from scripts.adapter_contract import (
    AdapterContractRegistry, AdapterDescriptor, VerificationEvidence,
)


class FakeAdapter:
    def execute(self, context):
        return {"ok": True}
    def verify(self, context, execution_result):
        return VerificationEvidence("receipt.json", "a" * 64, "read-after-write", "test-host", "confirmed")


def descriptor(**changes):
    values = dict(
        adapter_id="local-reader-v1", action="read",
        operations=("get",), input_types=("json",), risk_level="read_only",
        permissions=("resource:read",), reversible=False, timeout_seconds=5.0,
        idempotency_required=True, max_calls=100, rollback_supported=False,
        verification_method="read-after-read", evidence_type="sha256_receipt",
    )
    values.update(changes)
    return AdapterDescriptor(**values)


class AdapterContractTests(unittest.TestCase):
    def test_register_freeze_and_resolve_with_granted_capability(self):
        registry = AdapterContractRegistry()
        registry.register(descriptor(), FakeAdapter())
        registry.freeze()
        item = registry.resolve("read", "get", "json", ("resource:read",))
        self.assertEqual(item.descriptor.adapter_id, "local-reader-v1")

    def test_registry_must_be_frozen_before_resolve(self):
        registry = AdapterContractRegistry()
        registry.register(descriptor(), FakeAdapter())
        with self.assertRaises(RuntimeError):
            registry.resolve("read", "get", "json", ("resource:read",))

    def test_unknown_action_is_denied(self):
        registry = AdapterContractRegistry().freeze()
        with self.assertRaises(KeyError):
            registry.resolve("unknown", "get", "json")

    def test_unlisted_operation_is_denied(self):
        registry = AdapterContractRegistry()
        registry.register(descriptor(), FakeAdapter())
        registry.freeze()
        with self.assertRaises(PermissionError):
            registry.resolve("read", "delete", "json", ("resource:read",))

    def test_missing_permission_is_denied(self):
        registry = AdapterContractRegistry()
        registry.register(descriptor(), FakeAdapter())
        registry.freeze()
        with self.assertRaises(PermissionError):
            registry.resolve("read", "get", "json", ())

    def test_adapter_must_implement_execute_and_verify(self):
        registry = AdapterContractRegistry()
        with self.assertRaises(TypeError):
            registry.register(descriptor(), lambda _: None)

    def test_registration_after_freeze_is_denied(self):
        registry = AdapterContractRegistry().freeze()
        with self.assertRaises(RuntimeError):
            registry.register(descriptor(), FakeAdapter())

    def test_critical_contract_invariants(self):
        with self.assertRaises(ValueError):
            descriptor(risk_level="unknown")
        with self.assertRaises(ValueError):
            descriptor(rollback_supported=True, reversible=False)
        with self.assertRaises(ValueError):
            descriptor(timeout_seconds=0)

    def test_verification_evidence_requires_real_sha256_shape(self):
        with self.assertRaises(ValueError):
            VerificationEvidence("receipt", "not-a-hash", "read-after-write", "host", "confirmed")


if __name__ == "__main__":
    unittest.main()
