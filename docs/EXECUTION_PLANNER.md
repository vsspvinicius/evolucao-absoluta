# Planejador de execução controlada — V11.8.0

## Objetivo
Converter tarefas propostas em um plano ordenado por dependências e validar eventos de autorização, início, conclusão, bloqueio e falha.

## Uso
```powershell
python scripts/execution_planner.py
python scripts/execution_planner.py architecture/execution_plan.example.json --output execution-plan.json
python scripts/execution_planner.py --events events.json --output execution-state.json
python -m unittest tests.test_execution_planner -v
```
Saídas não sobrescrevem arquivos existentes.

## Modelo de estados
`planned → authorized → in_progress → completed`, com `blocked` e `failed` como estados alternativos. Tarefas que não exigem autorização podem iniciar de `planned`. Dependências precisam estar concluídas antes do início. Conclusão exige referência de evidência.

## Evento de autorização
```json
{"task_id":"TASK-001","action":"authorize","approved":true,"approver":"responsável identificado","scope":"escopo autorizado"}
```
A autorização registrada é um dado declarado pelo operador, não uma autenticação do aprovador.

## Evento de conclusão
```json
{"task_id":"TASK-001","action":"complete","evidence":"caminho-ou-identificador-da-evidencia","recorded_by":"operador"}
```
O motor valida presença da referência, não autenticidade nem conteúdo da evidência.

## Limites de segurança
- O motor planeja e valida eventos; não chama APIs externas, não inicia processos e não executa tarefas.
- Nenhum estado é considerado concluído sem referência de evidência.
- Uma referência não prova que a tarefa ocorreu ou que o resultado é correto.
- Autorizações e identidade de aprovadores não são criptograficamente verificadas.
- O plano não concede permissão geral: cada tarefa tem sua própria exigência de autorização.
- Lotes de eventos são atômicos no validador: se algum evento falhar, nenhum estado parcial é retornado como aplicado.
- Eventos são processados em memória; persistência, trilha imutável e concorrência transacional não estão implementadas.
- Estados bloqueados por erro não devem ser tratados como execução bem-sucedida.
