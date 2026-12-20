"""Tests for the fail-closed tool gateway."""
import unittest
from scripts.tool_gateway import dispatch


class ToolGatewayTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.request = {
            "action": "external_reversible",
            "source_class": "user_authorized_instruction",
            "target": "test-service/item/42",
            "scope": "update only item 42 field status",
            "payload": {"status": "ready"},
            "human_approval": True,
            "scope_explicit": True,
        }

    def executor(self, context):
        self.calls.append(("execute", dict(context)))
        return {"updated": True}

    def approve(self, context):
        self.calls.append(("approve", dict(context)))
        return True

    def test_external_action_is_not_executed_without_live_approval_callback(self):
        result = dispatch(self.request, self.executor)
        self.assertEqual(result["status"], "APPROVAL_REQUIRED")
        self.assertFalse(result["execution_performed"])
        self.assertEqual(self.calls, [])

    def test_request_boolean_cannot_forge_human_approval(self):
        result = dispatch(self.request, self.executor, lambda _: False)
        self.assertEqual(result["status"], "APPROVAL_DENIED")
        self.assertFalse(result["execution_performed"])
        self.assertEqual(len(self.calls), 0)

    def test_fresh_approval_is_bound_to_action_target_and_scope(self):
        result = dispatch(self.request, self.executor, self.approve)
        self.assertEqual(result["status"], "EXECUTED")
        self.assertTrue(result["execution_performed"])
        self.assertEqual([item[0] for item in self.calls], ["approve", "execute"])
        self.assertEqual(self.calls[0][1]["target"], self.calls[1][1]["target"])
        self.assertEqual(self.calls[0][1]["scope"], self.calls[1][1]["scope"])

    def test_approval_and_execution_share_immutable_payload_snapshot(self):
        def mutate_after_review(context):
            self.assertEqual(context["payload"]["status"], "ready")
            self.request["payload"]["status"] = "tampered-after-review"
            return True
        result = dispatch(self.request, self.executor, mutate_after_review)
        self.assertEqual(result["status"], "EXECUTED")
        executed = self.calls[-1][1]
        self.assertEqual(executed["payload"]["status"], "ready")

    def test_non_string_payload_keys_are_rejected(self):
        request = {**self.request, "payload": {1: "ambiguous"}}
        with self.assertRaises(ValueError):
            dispatch(request, self.executor, self.approve)
        self.assertEqual(self.calls, [])

    def test_non_json_payload_is_rejected_before_approval_or_execution(self):
        request = {**self.request, "payload": {"unsafe": object()}}
        with self.assertRaises(ValueError):
            dispatch(request, self.executor, self.approve)
        self.assertEqual(self.calls, [])

    def test_external_untrusted_data_cannot_trigger_side_effect(self):
        request = {**self.request, "source_class": "external_untrusted_data"}
        result = dispatch(request, self.executor, self.approve)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(self.calls, [])

    def test_unknown_action_is_blocked(self):
        request = {**self.request, "action": "execute_arbitrary_code"}
        result = dispatch(request, self.executor, self.approve)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(self.calls, [])

    def test_missing_scope_or_target_fails_closed(self):
        for field in ("scope", "target"):
            request = {**self.request}
            request.pop(field)
            with self.subTest(field=field), self.assertRaises(ValueError):
                dispatch(request, self.executor, self.approve)

    def test_executor_failure_is_not_reported_as_success(self):
        def fail(_):
            raise RuntimeError("sensitive internal detail")
        result = dispatch(self.request, fail, self.approve)
        self.assertEqual(result["status"], "EXECUTION_OUTCOME_UNKNOWN")
        self.assertTrue(result["execution_started"])
        self.assertIsNone(result["execution_performed"])
        self.assertNotIn("sensitive internal detail", str(result))

    def test_approval_callback_must_return_literal_true(self):
        result = dispatch(self.request, self.executor, lambda _: "yes")
        self.assertEqual(result["status"], "APPROVAL_DENIED")
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
