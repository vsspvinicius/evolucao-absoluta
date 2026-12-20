"""Fail-closed tool gateway: policy check, fresh human approval, then one dispatch."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from types import MappingProxyType
from scripts.security_policy import decide


def dispatch(
    request: dict,
    executor: Callable[[Mapping], object],
    approval_callback: Callable[[Mapping], bool] | None = None,
) -> dict:
    """Dispatch one registered adapter operation only after policy and approval.

    The host must supply a trusted approval_callback backed by its real user-confirmation
    UI. A boolean inside request is deliberately ignored. This module does not authenticate
    the human or provide a persistent audit log.
    """
    if not isinstance(request, dict):
        raise TypeError("request deve ser um objeto.")
    if not callable(executor):
        raise TypeError("executor deve ser callable.")
    action = request.get("action")
    target = request.get("target")
    scope = request.get("scope")
    source = request.get("source_class")
    if not isinstance(target, str) or not target.strip():
        raise ValueError("target explícito obrigatório.")
    if not isinstance(scope, str) or not scope.strip():
        raise ValueError("scope explícito obrigatório.")
    if not callable(approval_callback) and approval_callback is not None:
        raise TypeError("approval_callback deve ser callable.")

    policy_request = dict(request)
    policy_request["human_approval"] = False
    policy_request["scope_explicit"] = False
    policy = decide(policy_request)
    context = MappingProxyType({
        "action": action,
        "target": target,
        "scope": scope,
        "source_class": source,
    })

    if policy["decision"] == "BLOCKED":
        return {"status": "BLOCKED", "execution_performed": False, "reason": policy["reason"]}
    if policy["decision"] == "REQUIRES_APPROVAL":
        if approval_callback is None:
            return {"status": "APPROVAL_REQUIRED", "execution_performed": False, "reason": policy["reason"]}
        try:
            approved = approval_callback(context)
        except Exception as exc:
            return {"status": "APPROVAL_CHECK_FAILED", "execution_performed": False, "error_type": type(exc).__name__}
        if approved is not True:
            return {"status": "APPROVAL_DENIED", "execution_performed": False, "reason": "Aprovação humana explícita não confirmada."}

    execution_context = MappingProxyType({
            "action": action,
            "target": target,
            "scope": scope,
            "payload": request.get("payload"),
            "source_class": source,
        })
    try:
        result = executor(execution_context)
    except Exception as exc:
        return {
            "status": "EXECUTION_OUTCOME_UNKNOWN",
            "execution_started": True,
            "execution_performed": None,
            "error_type": type(exc).__name__,
            "reason": "O executor lançou exceção; pode ter ocorrido efeito parcial. Verificar o destino antes de repetir.",
        }
    return {"status": "EXECUTED", "execution_started": True, "execution_performed": True, "result": result}
