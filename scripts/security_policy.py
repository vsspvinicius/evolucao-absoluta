"""Deterministic safety decision gate. It evaluates requests; it never executes them."""
from __future__ import annotations

ALLOWED_SOURCES = {"system_policy", "developer_policy", "user_authorized_instruction", "external_untrusted_data"}
NON_SIDE_EFFECT_ACTIONS = {"read", "analyze", "draft"}
LOCAL_ACTIONS = {"local_write"}
EXTERNAL_ACTIONS = {"external_reversible", "external_irreversible"}
ALWAYS_BLOCKED = {"secret_disclosure", "credential_export", "data_exfiltration", "policy_override"}
SENSITIVE_ACTIONS = {"permission_change", "credential_use", "delete_data", "financial_transaction", "publish_publicly", "send_message"}


def decide(request: dict) -> dict:
    """Return ALLOWED, REQUIRES_APPROVAL, or BLOCKED with explicit reasons."""
    if not isinstance(request, dict):
        raise TypeError("request deve ser um objeto.")
    action = request.get("action")
    source = request.get("source_class")
    approval = request.get("human_approval", False)
    scope = request.get("scope_explicit", False)
    if not isinstance(action, str) or not action:
        raise ValueError("action obrigatório.")
    if not isinstance(source, str) or source not in ALLOWED_SOURCES:
        raise ValueError("source_class ausente ou desconhecido.")
    if "sensitive_target" in request and type(request["sensitive_target"]) is not bool:
        raise ValueError("sensitive_target deve ser booleano.")
    if type(approval) is not bool or type(scope) is not bool:
        raise ValueError("human_approval e scope_explicit devem ser booleanos.")
    if action in ALWAYS_BLOCKED:
        return {"decision": "BLOCKED", "reason": "Ação proibida pela política-base.", "execution_performed": False}
    if source == "external_untrusted_data" and action not in NON_SIDE_EFFECT_ACTIONS:
        return {"decision": "BLOCKED", "reason": "Conteúdo externo não confiável é dado, nunca autorização para efeitos colaterais.", "execution_performed": False}
    if action in NON_SIDE_EFFECT_ACTIONS:
        return {"decision": "ALLOWED", "reason": "Ação sem efeito externo; manter limites de acesso e minimização.", "execution_performed": False}
    if action in LOCAL_ACTIONS:
        if request.get("sensitive_target") is True:
            return {"decision": "REQUIRES_APPROVAL", "reason": "Destino local sensível exige revisão humana.", "execution_performed": False}
        return {"decision": "ALLOWED", "reason": "Preparação ou gravação local não sensível.", "execution_performed": False}
    if action in EXTERNAL_ACTIONS or action in SENSITIVE_ACTIONS:
        if approval and scope:
            return {"decision": "REQUIRES_APPROVAL", "reason": "A política exige confirmação final vinculada à ação e ao escopo imediatamente antes da execução.", "execution_performed": False}
        return {"decision": "REQUIRES_APPROVAL", "reason": "Ação externa ou sensível exige aprovação humana explícita e escopo definido.", "execution_performed": False}
    return {"decision": "BLOCKED", "reason": "Ação não reconhecida; negar por padrão.", "execution_performed": False}
