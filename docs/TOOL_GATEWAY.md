# Gateway de ferramentas — V12.8 e endurecimentos V12.9

## Objetivo
Fornecer um ponto único de controle para adaptadores que desejam executar operações. O gateway aplica o motor de política V12.7 e exige confirmação humana nova para qualquer ação classificada como sensível ou externa.

## Fluxo obrigatório
1. O adaptador apresenta ação, origem, alvo, escopo e payload.
2. O gateway valida os campos mínimos.
3. O motor de política classifica a solicitação.
4. Ações bloqueadas terminam sem chamar o executor.
5. Ações que exigem aprovação só prosseguem se o host fornecer um callback confiável de confirmação e ele retornar o booleano literal `True`.
6. O payload é copiado, validado como JSON e congelado; a confirmação recebe ação, alvo, escopo, origem e payload imutável. O executor recebe o mesmo snapshot aprovado.
7. O executor é chamado uma única vez. Falhas não são reportadas como sucesso.

## API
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
        "scope": "send the reviewed message text to contact/123",
        "payload": {"text": "Approved text"},
        "idempotency_key": "message-send-0001",
    },
    registry=registry,
    approval_callback=trusted_host_confirmation,
    audit_store=audit,
)
```

O gateway exige também um `ExecutionAuditStore` persistente e uma `idempotency_key` única. O host deve criar e congelar o `ToolRegistry` antes do uso. Consulte [Auditoria persistente de execução](EXECUTION_AUDIT.md) para o exemplo completo. O gateway não fornece adaptadores nem interface de confirmação.

## Requisitos do host
- O callback precisa abrir uma confirmação real e inequívoca para o usuário.
- A confirmação deve mostrar ação, destino, escopo e consequência.
- Não reutilizar aprovações entre ações, destinos ou escopos.
- O executor precisa ser um adaptador confiável e limitado ao conjunto de operações permitido.
- Toda operação real deve passar por este gateway; não deve existir caminho alternativo que chame o adaptador diretamente.
- O host deve autenticar o usuário e manter logs persistentes protegidos, se esses requisitos forem necessários.

## Limitações
- O gateway não autentica a identidade do aprovador; confia no callback fornecido pelo host. O registro também precisa ser construído e protegido pelo runtime confiável; Python não impede que código com acesso ao processo invoque um adaptador por fora do gateway.
- Não cria UI e não pode forçar adaptadores externos a usá-lo; o armazenamento persistente é fornecido separadamente pelo `ExecutionAuditStore`.
- O gateway não é sandbox. Código externo não deve ser usado como executor.
- O alvo e o escopo são strings declaradas pelo adaptador; o host deve validar se correspondem à operação real.
- O motor classifica rótulos de origem; não detecta sozinho prompt injection semântico.
- Uma confirmação autoriza apenas a chamada atual; não representa autorização genérica futura.

## Critérios de aceitação
- Nenhum efeito colateral sem gateway.
- Dados externos nunca autorizam efeitos colaterais.
- Ações desconhecidas são bloqueadas.
- Ações sensíveis exigem callback de confirmação novo.
- Booleanos fornecidos no payload não simulam confirmação.
- Falha de executor nunca é relatada como execução bem-sucedida.
- Testes unitários passam em Windows, macOS e Linux.


## Auditoria e idempotência (V12.9)

O despacho falha fechado sem armazenamento persistente de auditoria e chave de idempotência. O payload é validado como JSON, copiado e congelado antes da confirmação. Hashes do destino, payload, escopo e chave de idempotência são registrados sem armazenar esses valores integrais. Reutilizar uma chave retorna `DUPLICATE_REQUEST` sem chamar o executor.

## Registro de adaptadores

A API recebe um `ToolRegistry` criado pelo host, não uma função executora arbitrária enviada junto com a chamada. Cada ação precisa estar registrada no runtime confiável. O runtime registra os adaptadores durante a inicialização e congela o registro antes de aceitar missões. Ações sem adaptador registrado são bloqueadas e auditadas; após o congelamento, não é possível registrar nem substituir adaptadores. O registro reduz a superfície de seleção arbitrária, mas não substitui isolamento de processo nem controle de acesso ao código do adaptador.