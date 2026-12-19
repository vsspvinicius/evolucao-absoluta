# Monitoramento e recuperação — V11.9.0

## Objetivo
Analisar estados registrados do planejador de execução, identificar tarefas bloqueadas/falhas, calcular dependentes transitivos e produzir opções de recuperação para revisão humana.

## Uso
```powershell
python scripts/recovery_monitor.py
python scripts/recovery_monitor.py --state execution-state.json --observations recovery-observations.json --output recovery-report.json
python -m unittest tests.test_recovery_monitor -v
```
O relatório de saída não sobrescreve arquivo existente.

## Entrada de observações
```json
[
  {"task_id":"TASK-002","reason":"Endpoint de validação indisponível; incidente registrado INC-123"}
]
```
Observações são informações declaradas pelo operador; não são evidência autenticada.

## O que o motor detecta
- Tarefas em estado `blocked` ou `failed`.
- Dependentes transitivos potencialmente afetados.
- Tarefas que aguardam pré-requisitos não concluídos.
- Ausência de motivo registrado para falha/bloqueio.

## Recuperação
Para cada falha/bloqueio, apresenta alternativas: tentar novamente após resolver a causa e verificar idempotência; revisar plano; ou substituir/cancelar e reavaliar dependências. Todas exigem revisão e autorização humana.

## Limites
- Não há monitoramento em tempo real nem integração com telemetria externa.
- Não infere causa-raiz como fato.
- Não executa retry, rollback, cancelamento ou replanejamento.
- Não autentica evidências, eventos ou identidade de operadores.
- A análise de dependentes é estrutural; não comprova impacto operacional.
