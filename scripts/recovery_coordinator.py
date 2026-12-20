"""Conservative reconciliation for interrupted or unverified operations.

This module never re-dispatches work. A trusted destination verifier classifies
the observed external state; only independently validated evidence can close
an operation as verified.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from scripts.adapter_contract import VerificationEvidence
from scripts.execution_audit import ExecutionAuditStore


class RecoveryCoordinator:
    def __init__(
        self,
        *,
        audit_store: ExecutionAuditStore,
        destination_verifier: Callable[[str, Mapping], Mapping],
        evidence_validator: Callable[[str, Mapping, VerificationEvidence], bool],
    ):
        if not isinstance(audit_store, ExecutionAuditStore):
            raise TypeError("ExecutionAuditStore obrigatório.")
        if not callable(destination_verifier) or not callable(evidence_validator):
            raise TypeError("Verificador do destino e validador de evidência são obrigatórios.")
        self._audit = audit_store
        self._verify_destination = destination_verifier
        self._validate_evidence = evidence_validator

    def reconcile(self) -> dict:
        """Inspect pending operations; never retry or compensate automatically."""
        pending = self._audit.unresolved_executions()
        if pending["status"] == "BLOCKED":
            return {"status": "BLOCKED", "items": [], "reason": "Integridade da auditoria comprometida."}
        results = []
        for item in pending["items"]:
            correlation_id = item["correlation_id"]
            metadata = item["metadata"]
            try:
                observation = self._verify_destination(correlation_id, metadata)
                if not isinstance(observation, Mapping):
                    raise TypeError("Verificador deve retornar um mapeamento.")
                state = observation.get("state")
                if state == "applied":
                    evidence = observation.get("evidence")
                    if not isinstance(evidence, VerificationEvidence):
                        raise TypeError("Estado aplicado exige VerificationEvidence.")
                    if self._validate_evidence(correlation_id, metadata, evidence) is not True:
                        raise ValueError("Evidência externa não validada.")
                    self._audit.append(
                        "verified", correlation_id,
                        {
                            "evidence_reference": evidence.evidence_reference,
                            "evidence_sha256": evidence.evidence_sha256,
                            "verification_method": evidence.verification_method,
                            "verifier": evidence.verifier,
                            "observed_state": evidence.observed_state,
                            "reconciled": True,
                        },
                    )
                    results.append({"correlation_id": correlation_id, "state": "CONFIRMED_APPLIED"})
                elif state == "not_applied":
                    for field in ("observation_reference", "verification_method", "verifier"):
                        if not isinstance(observation.get(field), str) or not observation[field].strip():
                            raise ValueError("Estado not_applied exige referência, método e verificador.")
                    self._audit.append(
                        "reconciled_not_executed", correlation_id,
                        {"observation_reference": str(observation.get("observation_reference", "")),
                         "verification_method": str(observation.get("verification_method", "")),
                         "verifier": str(observation.get("verifier", "")),
                         "retry_authorized": False},
                    )
                    results.append({
                        "correlation_id": correlation_id,
                        "state": "CONFIRMED_NOT_APPLIED",
                        "retry_authorized": False,
                    })
                elif state == "unknown":
                    self._audit.append(
                        "reconciliation_unknown", correlation_id,
                        {"reason": str(observation.get("reason", "Estado externo inconclusivo."))},
                    )
                    results.append({"correlation_id": correlation_id, "state": "UNKNOWN"})
                else:
                    raise ValueError("Estado deve ser applied, not_applied ou unknown.")
            except Exception as exc:
                try:
                    self._audit.append(
                        "reconciliation_failed", correlation_id,
                        {"error_type": type(exc).__name__},
                    )
                except Exception:
                    pass
                results.append({
                    "correlation_id": correlation_id,
                    "state": "RECONCILIATION_FAILED",
                    "error_type": type(exc).__name__,
                })
        final = self._audit.unresolved_executions()
        if final["status"] == "BLOCKED":
            status = "BLOCKED"
        elif final["pending_count"]:
            status = "RECONCILIATION_REQUIRED"
        else:
            status = "CLEAN"
        return {"status": status, "results": results, "remaining": final.get("pending_count")}
