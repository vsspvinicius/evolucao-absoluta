"""Validated adapter contracts for the V12.10 runtime boundary.

This module defines capabilities and interfaces only. It does not execute tools,
authenticate users, enforce operating-system isolation, or prove external effects.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Protocol, runtime_checkable
from types import MappingProxyType
import re

HEX64 = re.compile(r"^[0-9a-f]{64}$")
RISK_LEVELS = frozenset({"read_only", "low", "medium", "high", "critical"})


@dataclass(frozen=True)
class AdapterDescriptor:
    adapter_id: str
    action: str
    operations: tuple[str, ...]
    input_types: tuple[str, ...]
    risk_level: str
    permissions: tuple[str, ...]
    reversible: bool
    timeout_seconds: float
    idempotency_required: bool
    max_calls: int
    rollback_supported: bool
    verification_method: str
    evidence_type: str

    def __post_init__(self):
        for name in ("adapter_id", "action", "risk_level", "verification_method", "evidence_type"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} obrigatório.")
        if self.risk_level not in RISK_LEVELS:
            raise ValueError("risk_level inválido.")
        for name in ("operations", "input_types", "permissions"):
            values = getattr(self, name)
            if not isinstance(values, tuple) or not values or any(not isinstance(v, str) or not v.strip() for v in values):
                raise ValueError(f"{name} deve ser tupla não vazia de strings.")
            if len(set(values)) != len(values):
                raise ValueError(f"{name} não pode conter duplicatas.")
        if type(self.reversible) is not bool or type(self.idempotency_required) is not bool or type(self.rollback_supported) is not bool:
            raise ValueError("Flags do adaptador devem ser booleanos.")
        if not isinstance(self.timeout_seconds, (int, float)) or isinstance(self.timeout_seconds, bool) or not isfinite(self.timeout_seconds) or self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds deve ser número finito positivo.")
        if type(self.max_calls) is not int or self.max_calls < 1:
            raise ValueError("max_calls deve ser inteiro positivo.")
        if self.rollback_supported and not self.reversible:
            raise ValueError("rollback_supported exige operação reversível.")
        if self.risk_level == "read_only" and (self.reversible or self.rollback_supported):
            raise ValueError("Adaptador read_only não pode declarar reversão ou rollback.")


@dataclass(frozen=True)
class VerificationEvidence:
    evidence_reference: str
    evidence_sha256: str
    verification_method: str
    verifier: str
    observed_state: str

    def __post_init__(self):
        for name in ("evidence_reference", "verification_method", "verifier", "observed_state"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} obrigatório.")
        if not isinstance(self.evidence_sha256, str) or not HEX64.fullmatch(self.evidence_sha256):
            raise ValueError("evidence_sha256 deve conter 64 caracteres hexadecimais minúsculos.")


@runtime_checkable
class ToolAdapter(Protocol):
    """Trusted host adapter. verify() must query the destination independently."""
    def execute(self, context: Mapping) -> object: ...
    def verify(self, context: Mapping, execution_result: object) -> VerificationEvidence: ...


@dataclass(frozen=True)
class RegisteredAdapter:
    descriptor: AdapterDescriptor
    adapter: ToolAdapter


class AdapterContractRegistry:
    """Capability registry; immutable after freeze and deny-by-default."""
    def __init__(self):
        self._items = {}
        self._frozen = False
        self._call_counts = {}

    @property
    def is_frozen(self):
        return self._frozen

    def register(self, descriptor: AdapterDescriptor, adapter: ToolAdapter):
        if self._frozen:
            raise RuntimeError("Registro congelado; adaptadores não podem ser alterados.")
        if not isinstance(descriptor, AdapterDescriptor):
            raise TypeError("AdapterDescriptor obrigatório.")
        if not isinstance(adapter, ToolAdapter):
            raise TypeError("Adaptador deve implementar execute() e verify().")
        if descriptor.action in self._items:
            raise ValueError("Ação já registrada.")
        self._items[descriptor.action] = RegisteredAdapter(descriptor, adapter)
        self._call_counts[descriptor.action] = 0

    def freeze(self):
        self._items = MappingProxyType(dict(self._items))
        self._call_counts = MappingProxyType(dict(self._call_counts))
        self._frozen = True
        return self

    def resolve(self, action: str, operation: str, input_type: str, granted_permissions=()):
        if not self._frozen:
            raise RuntimeError("Registro deve ser congelado antes da resolução.")
        item = self._items.get(action)
        if item is None:
            raise KeyError("Ação sem adaptador registrado.")
        descriptor = item.descriptor
        if operation not in descriptor.operations:
            raise PermissionError("Operação fora das capacidades declaradas.")
        if input_type not in descriptor.input_types:
            raise TypeError("Tipo de entrada fora das capacidades declaradas.")
        if not set(descriptor.permissions).issubset(set(granted_permissions)):
            raise PermissionError("Permissões necessárias não foram concedidas.")
        return item

    def descriptors(self):
        if not self._frozen:
            raise RuntimeError("Registro deve ser congelado antes da inspeção.")
        return tuple(item.descriptor for item in self._items.values())
