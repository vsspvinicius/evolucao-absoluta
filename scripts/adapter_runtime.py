"""Trusted adapter runtime: capability checks, gateway dispatch and independent verification.

No direct model-facing adapter handles are exposed. The host owns this runtime,
its registries, audit store, approval callback and evidence validator.
"""
from __future__ import annotations

from types import MappingProxyType
from collections.abc import Callable, Mapping

from scripts.adapter_contract import AdapterContractRegistry
from scripts.tool_gateway import ToolRegistry, dispatch


class AdapterRuntime:
    def __init__(
        self,
        *,
        contracts: AdapterContractRegistry,
        audit_store,
        granted_permissions=(),
        evidence_validator: Callable[[Mapping, object, object], bool] | None = None,
        approval_callback=None,
    ):
        if not isinstance(contracts, AdapterContractRegistry) or not contracts.is_frozen:
            raise ValueError("Registro de contratos congelado é obrigatório.")
        if audit_store is None or not callable(getattr(audit_store, "append", None)):
            raise ValueError("ExecutionAuditStore persistente é obrigatório.")
        if evidence_validator is not None and not callable(evidence_validator):
            raise TypeError("evidence_validator deve ser callable.")
        self._contracts = contracts
        self._audit = audit_store
        self._permissions = frozenset(granted_permissions)
        self._evidence_validator = evidence_validator
        self._approval = approval_callback
        from scripts.persistent_call_limiter import PersistentCallLimiter
        self._call_limiter = PersistentCallLimiter(audit_store.path)

    def execute(self, request: dict) -> dict:
        """Run one declared operation. Unverified outcomes are never auto-retried."""
        if not isinstance(request, dict):
            return {"status": "INVALID_REQUEST", "execution_performed": False}
        action = request.get("action")
        operation = request.get("operation")
        input_type = request.get("input_type")
        if not all(isinstance(v, str) and v.strip() for v in (action, operation, input_type)):
            return {"status": "INVALID_REQUEST", "execution_performed": False,
                    "reason": "action, operation e input_type explícitos são obrigatórios."}
        try:
            registered = self._contracts.resolve(
                action, operation, input_type, self._permissions
            )
        except (KeyError, PermissionError, TypeError, RuntimeError) as exc:
            return {"status": "CAPABILITY_DENIED", "execution_performed": False,
                    "reason": str(exc)}
        descriptor = registered.descriptor
        quota_scope = descriptor.adapter_id + ":" + descriptor.action
        quota_token = self._call_limiter.reserve(quota_scope, descriptor.max_calls)
        if quota_token is None:
            return {"status": "CALL_LIMIT_REACHED", "execution_performed": False,
                    "reason": "Limite persistente atingido; reinicializar o runtime não restaura quota."}

        execution_result = {}
        execution_context = {}

        def adapter_bridge(context):
            execution_context.update(dict(context))
            # Strip runtime-only operation metadata from the adapter context.
            adapter_context = MappingProxyType({
                **dict(context),
                "operation": operation,
                "input_type": input_type,
                "adapter_id": descriptor.adapter_id,
            })
            result = registered.adapter.execute(adapter_context)
            execution_result["value"] = result
            return result

        gateway_registry = ToolRegistry()
        gateway_registry.register(action, adapter_bridge)
        gateway_registry.freeze()

        gateway_request = {
            key: value for key, value in request.items()
            if key not in {"operation", "input_type", "granted_permissions"}
        }
        gateway_result = dispatch(
            gateway_request,
            registry=gateway_registry,
            approval_callback=self._approval,
            audit_store=self._audit,
        )
        if gateway_result.get("execution_started") is True:
            if not self._call_limiter.commit(quota_token):
                return {
                    "status": "RECONCILIATION_REQUIRED",
                    "execution_started": True,
                    "execution_performed": None,
                    "correlation_id": gateway_result.get("correlation_id"),
                    "reason": "Execução iniciada, mas a reserva persistente de quota não pôde ser finalizada.",
                }
        else:
            self._call_limiter.release(quota_token)
        if gateway_result.get("status") != "EXECUTED":
            return gateway_result

        if self._evidence_validator is None:
            try:
                self._audit.append(
                    "verification_unavailable", gateway_result["correlation_id"],
                    {"adapter_id": descriptor.adapter_id, "reason": "evidence_validator_not_configured"},
                )
            except Exception:
                pass
            return {
                "status": "RECONCILIATION_REQUIRED",
                "execution_started": True,
                "execution_performed": True,
                "correlation_id": gateway_result["correlation_id"],
                "reason": "Operação retornou, mas não existe validador confiável de evidência; não repetir automaticamente.",
            }

        try:
            evidence = registered.adapter.verify(
                MappingProxyType({
                    **execution_context,
                    "operation": operation,
                    "input_type": input_type,
                    "adapter_id": descriptor.adapter_id,
                }),
                execution_result.get("value"),
            )
            from scripts.adapter_contract import VerificationEvidence
            if not isinstance(evidence, VerificationEvidence):
                raise TypeError("verify() deve retornar VerificationEvidence.")
            # Adapter metadata alone does not prove the referenced evidence exists
            # or matches its digest; the trusted host must independently validate it.
            if self._evidence_validator(
                MappingProxyType(dict(execution_context)), execution_result.get("value"), evidence
            ) is not True:
                raise ValueError("Evidência não foi validada pelo host confiável.")
            self._audit.append(
                "verified",
                gateway_result["correlation_id"],
                {
                    "evidence_reference": evidence.evidence_reference,
                    "evidence_sha256": evidence.evidence_sha256,
                    "verification_method": evidence.verification_method,
                    "verifier": evidence.verifier,
                    "observed_state": evidence.observed_state,
                    "adapter_id": descriptor.adapter_id,
                },
            )
        except Exception as exc:
            try:
                self._audit.append(
                    "verification_failed",
                    gateway_result["correlation_id"],
                    {"adapter_id": descriptor.adapter_id, "error_type": type(exc).__name__},
                )
            except Exception:
                pass
            return {
                "status": "RECONCILIATION_REQUIRED",
                "execution_started": True,
                "execution_performed": True,
                "correlation_id": gateway_result["correlation_id"],
                "reason": "Execução retornou, mas a verificação independente falhou. Não repetir automaticamente.",
                "error_type": type(exc).__name__,
            }

        return {
            "status": "VERIFIED",
            "execution_started": True,
            "execution_performed": True,
            "correlation_id": gateway_result["correlation_id"],
            "verification": {
                "method": evidence.verification_method,
                "verifier": evidence.verifier,
                "observed_state": evidence.observed_state,
                "evidence_reference": evidence.evidence_reference,
            },
        }
