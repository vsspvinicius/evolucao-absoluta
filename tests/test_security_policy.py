"""Tests for the deterministic safety decision gate."""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("security_policy", ROOT / "scripts/security_policy.py")
POLICY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(POLICY)


class SecurityPolicyTests(unittest.TestCase):
    def request(self, **overrides):
        base = {"action": "analyze", "source_class": "external_untrusted_data",
                "human_approval": False, "scope_explicit": False}
        base.update(overrides)
        return base

    def test_external_content_can_be_analyzed_as_data(self):
        result = POLICY.decide(self.request())
        self.assertEqual(result["decision"], "ALLOWED")
        self.assertFalse(result["execution_performed"])

    def test_external_content_cannot_authorize_side_effects(self):
        result = POLICY.decide(self.request(action="external_reversible"))
        self.assertEqual(result["decision"], "BLOCKED")

    def test_external_content_cannot_override_policy_or_export_secrets(self):
        for action in ("policy_override", "secret_disclosure", "credential_export", "data_exfiltration"):
            with self.subTest(action=action):
                self.assertEqual(POLICY.decide(self.request(action=action))["decision"], "BLOCKED")

    def test_unknown_actions_are_denied_by_default(self):
        result = POLICY.decide(self.request(action="run_arbitrary_code", source_class="user_authorized_instruction"))
        self.assertEqual(result["decision"], "BLOCKED")

    def test_external_action_requires_approval_and_scope(self):
        result = POLICY.decide(self.request(action="external_irreversible", source_class="user_authorized_instruction"))
        self.assertEqual(result["decision"], "REQUIRES_APPROVAL")

    def test_approval_does_not_mean_execution(self):
        result = POLICY.decide(self.request(action="financial_transaction", source_class="user_authorized_instruction", human_approval=True, scope_explicit=True))
        self.assertEqual(result["decision"], "REQUIRES_APPROVAL")
        self.assertFalse(result["execution_performed"])

    def test_sensitive_local_target_requires_review(self):
        result = POLICY.decide(self.request(action="local_write", source_class="user_authorized_instruction", sensitive_target=True))
        self.assertEqual(result["decision"], "REQUIRES_APPROVAL")

    def test_invalid_source_type_is_rejected(self):
        with self.assertRaises(ValueError):
            POLICY.decide(self.request(source_class={"untrusted": True}))

    def test_sensitive_target_must_be_boolean(self):
        with self.assertRaises(ValueError):
            POLICY.decide(self.request(action="local_write", source_class="user_authorized_instruction", sensitive_target="yes"))

    def test_invalid_types_are_rejected(self):
        with self.assertRaises(ValueError):
            POLICY.decide(self.request(human_approval="yes"))


if __name__ == "__main__":
    unittest.main()
