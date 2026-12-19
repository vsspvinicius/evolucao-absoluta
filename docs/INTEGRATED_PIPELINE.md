# Pipeline integrado — V11.7.0

## Objetivo
Orquestrar os motores de diagnóstico de oportunidades, seleção de propostas e análise de resultados em uma execução reproduzível.

## Fluxo
1. `opportunity_engine.diagnose` valida observações, oportunidades e inventário; produz entrada para o motor de decisão.
2. `decision_engine.evaluate` classifica propostas e seleciona um portfólio sujeito a orçamento e dependências.
3. `outcome_engine.evaluate` analisa os resultados fornecidos.
4. O pipeline verifica referências entre resultados e propostas desta execução e sinaliza referências ausentes ou propostas não selecionadas.

## Uso
```powershell
python scripts/pipeline_engine.py
python scripts/pipeline_engine.py --opportunities architecture/opportunity_diagnostic.example.json --inventory architecture/capability_map.json --outcomes architecture/outcome_records.example.json --output pipeline-report.json
python -m unittest tests.test_pipeline_engine -v
```
O relatório de saída não sobrescreve arquivo existente.

## Estados
- `BLOCKED`: uma etapa não passou pela validação de entrada; etapas seguintes não são executadas.
- `REVIEW_REQUIRED`: há alertas, incertezas ou itens que exigem análise humana.
- `READY_FOR_HUMAN_REVIEW`: fluxo concluído sem bloqueios; não significa autorização para executar propostas.

## Limites e governança
- O pipeline processa arquivos fornecidos; não realiza execução operacional das propostas.
- Uma proposta selecionada é recomendação, não autorização.
- Resultado associado a proposta não comprova causalidade.
- Referências de resultados a propostas não presentes no diagnóstico são sinalizadas, não descartadas, pois podem ser registros históricos.
- Nenhum peso, critério ou estado de governança é alterado automaticamente.
- O pipeline não implementa persistência transacional, agendamento ou execução autônoma.
