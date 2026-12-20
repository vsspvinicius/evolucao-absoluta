"""Fail-closed tool gateway with approval-bound payload and mandatory audit."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from types import MappingProxyType
import hashlib
import json
import math
import uuid

from scripts.security_policy import decide
from scripts.execution_audit import DuplicateIdempotencyKey


class ToolRegistry:
    """Trusted runtime registry mapping policy actions to approved adapters."""

    def __init__(self):
        self._adapters = {}
        self._frozen = False

    @property
    def is_frozen(self):
        return self._frozen

    def register(self, action, adapter):
        if self._frozen:
            raise RuntimeError("ToolRegistry congelado; não é possível registrar novos adaptadores.")
        if not isinstance(action, str) or not action.strip():
            raise ValueError("action obrigatório.")
        if not callable(adapter):
            raise TypeError("adapter deve ser callable.")
        if action in self._adapters:
            raise ValueError("Ação já registrada: " + action)
        self._adapters[action] = adapter

    def freeze(self):
        if not self._frozen:
            self._adapters = MappingProxyType(dict(self._adapters))
            self._frozen = True
        return self

    def resolve(self, action):
        return self._adapters.get(action)


def _validate_json_value(value):
    if value is None or isinstance(value, (str, bool, int)):
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Números do payload devem ser finitos.")
        return
    if isinstance(value, list):
        for item in value:
            _validate_json_value(item)
        return
    if isinstance(value, dict):
        if any(not isinstance(key, str) for key in value):
            raise ValueError("Chaves do payload devem ser strings.")
        for item in value.values():
            _validate_json_value(item)
        return
    raise ValueError("payload deve conter apenas valores JSON válidos.")


def _freeze(value):
    if isinstance(value, dict):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(_freeze(item) for item in value)
    return value


def _snapshot_payload(value):
    _validate_json_value(value)
    normalized = json.loads(json.dumps(value, ensure_ascii=False, allow_nan=False))
    encoded = json.dumps(normalized, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return _freeze(normalized), hashlib.sha256(encoded).hexdigest()


def _sha256(value):
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _audit(audit_store, event_type, correlation_id, payload, idempotency_key=None):
    return audit_store.append(event_type, correlation_id, payload, idempotency_key)


def dispatch(
    request: dict,
    registry: ToolRegistry,
    approval_callback: Callable[[Mapping], bool] | None = None,
    audit_store=None,
) -> dict:
    """Dispatch only after policy, fresh approval when needed, and durable audit.

    registry must be created by the trusted host and maps policy actions to adapters.\n    audit_store must implement append(event_type, correlation_id, payload, idempotency_key=None).
    The caller must preserve the audit database/anchor independently for stronger trust.
    """
    if not isinstance(request, dict):
        raise TypeError("request deve ser um objeto.")
    if not isinstance(registry, ToolRegistry):
        return {"status": "REGISTRY_REQUIRED", "execution_performed": False, "reason": "ToolRegistry confiável é obrigatório."}
    if not registry.is_frozen:
        return {"status": "REGISTRY_NOT_FROZEN", "execution_performed": False, "reason": "ToolRegistry deve ser congelado antes do despacho."}
    if audit_store is None or not callable(getattr(audit_store, "append", None)):
        return {"status": "AUDIT_REQUIRED", "execution_performed": False, "reason": "Armazenamento de auditoria persistente é obrigatório."}

    action = request.get("action")
    if not isinstance(action, str) or not action.strip():
        return {"status": "INVALID_REQUEST", "execution_performed": False, "reason": "action obrigatório."}
    target = request.get("target")
    scope = request.get("scope")
    source = request.get("source_class")
    idempotency_key = request.get("idempotency_key")
    if not isinstance(idempotency_key, str) or not idempotency_key.strip():
        return {"status": "IDEMPOTENCY_KEY_REQUIRED", "execution_performed": False}
    if not isinstance(target, str) or not target.strip():
        return {"status": "INVALID_REQUEST", "execution_performed": False, "reason": "target explícito obrigatório."}
    if not isinstance(scope, str) or not scope.strip():
        return {"status": "INVALID_REQUEST", "execution_performed": False, "reason": "scope explícito obrigatório."}
    if not callable(approval_callback) and approval_callback is not None:
        return {"status": "INVALID_REQUEST", "execution_performed": False, "reason": "approval_callback deve ser callable."}

    try:
        payload, payload_sha256 = _snapshot_payload(request.get("payload"))
    except ValueError as exc:
        return {"status": "INVALID_PAYLOAD", "execution_performed": False, "reason": str(exc)}

    correlation_id = uuid.uuid4().hex
    executor = registry.resolve(action)
    audit_base = {
        "action": action, "target_sha256": _sha256(target), "scope_sha256": _sha256(scope),
        "source_class": source, "payload_sha256": payload_sha256,
    }
    try:
        _audit(audit_store, "requested", correlation_id, audit_base, idempotency_key)
    except DuplicateIdempotencyKey:
        return {"status": "DUPLICATE_REQUEST", "execution_performed": False, "reason": "Chave de idempotência já utilizada; nenhum novo despacho foi iniciado."}
    except Exception as exc:
        return {"status": "AUDIT_WRITE_FAILED", "execution_performed": False, "error_type": type(exc).__name__}

    if executor is None:
        try:
            _audit(audit_store, "blocked", correlation_id, {**audit_base, "reason": "Ação sem adaptador registrado."})
        except Exception:
            return {"status": "AUDIT_WRITE_FAILED", "execution_performed": False}
        return {"status": "BLOCKED", "execution_performed": False, "reason": "Ação sem adaptador registrado.", "correlation_id": correlation_id}

    policy_request = dict(request)
    policy_request["human_approval"] = False
    policy_request["scope_explicit"] = False
    try:
        policy = decide(policy_request)
    except (TypeError, ValueError) as exc:
        _audit(audit_store, "blocked", correlation_id, {**audit_base, "reason": str(exc)})
        return {"status": "BLOCKED", "execution_performed": False, "reason": str(exc), "correlation_id": correlation_id}

    context = MappingProxyType({
        "action": action, "target": target, "scope": scope,
        "source_class": source, "payload": payload, "correlation_id": correlation_id,
    })
    if policy["decision"] == "BLOCKED":
        try:
            _audit(audit_store, "blocked", correlation_id, {**audit_base, "reason": policy["reason"]})
        except Exception:
            return {"status": "AUDIT_WRITE_FAILED", "execution_performed": False}
        return {"status": "BLOCKED", "execution_performed": False, "reason": policy["reason"], "correlation_id": correlation_id}

    if policy["decision"] == "REQUIRES_APPROVAL":
        if approval_callback is None:
            try:
                _audit(audit_store, "approval_required", correlation_id, audit_base)
            except Exception as exc:
                return {"status": "AUDIT_WRITE_FAILED", "execution_performed": False, "error_type": type(exc).__name__}
            return {"status": "APPROVAL_REQUIRED", "execution_performed": False, "reason": policy["reason"], "correlation_id": correlation_id}
        try:
            approved = approval_callback(context)
        except Exception as exc:
            try:
                _audit(audit_store, "approval_check_failed", correlation_id, {**audit_base, "error_type": type(exc).__name__})
            except Exception:
                return {"status": "AUDIT_WRITE_FAILED", "execution_performed": False, "error_type": type(exc).__name__}
            return {"status": "APPROVAL_CHECK_FAILED", "execution_performed": False, "error_type": type(exc).__name__, "correlation_id": correlation_id}
        if approved is not True:
            try:
                _audit(audit_store, "approval_denied", correlation_id, audit_base)
            except Exception as exc:
                return {"status": "AUDIT_WRITE_FAILED", "execution_performed": False, "error_type": type(exc).__name__}
            return {"status": "APPROVAL_DENIED", "execution_performed": False, "reason": "Aprovação humana explícita não confirmada.", "correlation_id": correlation_id}
        try:
            _audit(audit_store, "approved", correlation_id, audit_base)
        except Exception as exc:
            return {"status": "AUDIT_WRITE_FAILED", "execution_performed": False, "error_type": type(exc).__name__}

    try:
        _audit(audit_store, "execution_started", correlation_id, audit_base)
    except Exception as exc:
        return {"status": "AUDIT_WRITE_FAILED", "execution_performed": False, "error_type": type(exc).__name__}

    execution_context = MappingProxyType({
        "action": action, "target": target, "scope": scope,
        "payload": payload, "source_class": source, "correlation_id": correlation_id,
        "idempotency_key": idempotency_key,
    })
    try:
        result = executor(execution_context)
    except Exception as exc:
        try:
            _audit(audit_store, "execution_outcome_unknown", correlation_id, {**audit_base, "error_type": type(exc).__name__})
        except Exception:
            pass
        return {
            "status": "EXECUTION_OUTCOME_UNKNOWN", "execution_started": True,
            "execution_performed": None, "error_type": type(exc).__name__, "correlation_id": correlation_id,
            "reason": "O executor lançou exceção; pode ter ocorrido efeito parcial. Verifique o destino antes de repetir.",
        }

    try:
        result_hash = _sha256(result)
        _audit(audit_store, "executed", correlation_id, {**audit_base, "result_sha256": result_hash})
    except Exception as exc:
        return {
            "status": "AUDIT_FINALIZATION_FAILED", "execution_started": True,
            "execution_performed": None, "error_type": type(exc).__name__, "correlation_id": correlation_id,
            "reason": "O executor retornou, mas o resultado não foi registrado. Verifique o destino antes de qualquer repetição.",
        }
    return {"status": "EXECUTED", "execution_started": True, "execution_performed": True, "result": result, "correlation_id": correlation_id}
