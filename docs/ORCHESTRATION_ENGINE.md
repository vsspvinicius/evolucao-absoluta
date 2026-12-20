# Núcleo de orquestração — V12.0.0

## Objetivo
Receber um contrato de missão e coordenar os motores determinísticos existentes em um único relatório rastreável.

## Fluxo
1. Validar identificador, objetivo, restrições e critérios de sucesso.
2. Executar o pipeline de diagnóstico, seleção de propostas e análise de resultados.
3. Se fornecido, construir plano ordenado por dependências.
4. Se fornecido estado de execução, monitorar falhas e dependências.
5. Classificar solicitações opcionais de ferramentas pelo gate de segurança; solicitações bloqueadas interrompem a missão e as sensíveis exigem revisão.
6. Consolidar etapas, alertas, bloqueios e fronteiras de autorização.

## Uso

    python scripts/orchestration_engine.py
    python scripts/orchestration_engine.py --mission architecture/mission.example.json --output mission-report.json
    python scripts/orchestration_engine.py --execution-state execution-state.json --observations recovery-observations.json
    python -m unittest tests.test_orchestration_engine -v

## Gate de ferramentas (V12.8)

A função `orchestrate(..., tool_requests=[...])` avalia solicitações pelo motor V12.7. Conteúdo externo não pode autorizar efeitos colaterais; pedidos bloqueados interrompem o planejamento; ações sensíveis marcam a missão como `REVIEW_REQUIRED`. O orquestrador apenas classifica, não executa ferramentas. Para despachar uma operação real, o adaptador deve usar `scripts/tool_gateway.py`.

## Estados
- BLOCKED: contrato inválido ou pipeline bloqueado.
- REVIEW_REQUIRED: há alertas, dependências pendentes ou estados que exigem revisão.
- READY_FOR_HUMAN_REVIEW: etapas concluídas sem bloqueio; não é autorização para agir.

## Limites
- Coordena funções determinísticas; não é agente autônomo geral.
- Não executa ferramentas externas nem tarefas.
- Não autentica autorizações, evidências ou identidade.
- Não agenda, mantém estado persistente ou fornece transações concorrentes.
- Não converte seleção de proposta em autorização.
- Não comprova causalidade nem valida o comportamento do modelo.
- Saída inicial pode exigir revisão devido a dependências ainda não concluídas.
