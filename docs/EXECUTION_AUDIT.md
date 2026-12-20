# Auditoria persistente de execução — V12.9

## Objetivo
Registrar cada despacho de ferramenta em um banco SQLite local com eventos encadeados por SHA-256. O gateway exige esse armazenamento e uma chave de idempotência antes de chamar o executor.

## Eventos
O fluxo registra, conforme aplicável:
- `requested`: solicitação aceita para avaliação, incluindo hashes do destino, escopo, payload e chave de idempotência.
- `blocked`: política negou a operação.
- `approval_required`, `approval_denied`, `approval_check_failed`: estado da confirmação.
- `approved`: callback confiável retornou o booleano literal `True`.
- `execution_started`: gravado antes de chamar o adaptador.
- `executed`: adaptador retornou e o hash do resultado foi registrado.
- `execution_outcome_unknown`: adaptador lançou exceção depois do início.
- `verified`: o host registrou evidência independente com referência, SHA-256, método e identidade do verificador; só então a operação sai da fila de reconciliação.
- `AUDIT_FINALIZATION_FAILED`: resultado não pôde ser registrado; tratar como incerto.

O banco guarda metadados mínimos e hashes do payload/escopo, não o conteúdo integral. Não inclua segredos em campos de metadados.

## Uso
```python
from scripts.execution_audit import ExecutionAuditStore
from scripts.tool_gateway import dispatch, ToolRegistry

audit = ExecutionAuditStore("runtime/execution-audit.sqlite3")
registry = ToolRegistry()
registry.register("send_message", connected_adapter)
registry.freeze()
result = dispatch(
    {
        "action": "send_message",
        "source_class": "user_authorized_instruction",
        "target": "contact/123",
        "scope": "send the reviewed message to contact/123",
        "payload": {"text": "Reviewed message"},
        "idempotency_key": "message-campaign-2026-0001",
    },
    registry=registry,
    approval_callback=trusted_host_confirmation,
    audit_store=audit,
)
print(result)
print(audit.verify())

# Depois de consultar o sistema de destino e validar a evidência:
if result.get("correlation_id"):
    audit.append("verified", result["correlation_id"], {
        "evidence_reference": "receipts/message-0001.json",
        "evidence_sha256": "<64 caracteres hexadecimais do arquivo de evidência>",
        "verification_method": "read-after-write no serviço de destino",
        "verifier": "runtime autenticado",
    })
```

Toda chamada ao gateway precisa fornecer `audit_store` e `idempotency_key`. Sem armazenamento de auditoria, chave ou confirmação exigida, o gateway não chama o executor. A mesma chave não pode iniciar um segundo despacho.

## Verificação
```powershell
python scripts/execution_audit.py verify runtime/execution-audit.sqlite3
```

Código de saída: 0 = CLEAN; 1 = BLOCKED; 2 = erro de entrada/operação.

## Recuperação e idempotência
Uma chave repetida retorna `DUPLICATE_REQUEST` e não inicia outro despacho. Se o processo cair depois do evento `execution_started`, mas antes de registrar o resultado, o estado deve ser tratado como incerto e reconciliado com o sistema de destino. O ledger não promete execução exatamente uma vez: isso depende de idempotência suportada pelo próprio serviço externo e de reconciliação.

## Integridade e limites
- Triggers SQLite bloqueiam UPDATE e DELETE pelas operações normais da aplicação.
- Cada evento incorpora o hash do anterior; `verify()` também executa `PRAGMA integrity_check`.
- Um administrador com acesso ao arquivo pode substituir o banco, remover triggers ou recalcular a cadeia.
- O banco local não autentica o usuário que aprovou a operação.
- A cadeia não é assinatura digital, WORM storage nem prova independente de execução.
- Para confiança mais forte, preserve uma âncora em outro ambiente protegido, fora da máquina que executa o agente.
- A evidência `executed` significa que o adaptador retornou e o retorno foi registrado; não prova, por si só, que o serviço externo produziu o efeito esperado. A operação permanece na fila `audit-pending` até o host registrar um evento `verified` com evidência independente da leitura do destino. O ledger não produz essa verificação sozinho.
