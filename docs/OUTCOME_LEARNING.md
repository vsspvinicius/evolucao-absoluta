# Registro e análise de resultados — V11.6.0

## Finalidade
Comparar previsões registradas antes de uma mudança com medições posteriores, preservando fonte, janela, unidade, baseline, confiança e revisão humana.

## Estados
- `planned`: expectativa registrada, sem resultado medido.
- `observed`: resultado informado com fonte identificada.
- `confirmed`: resultado classificado como confirmado após evidência documentada ou verificação independente.
- `disputed`: medição contestada; exige revisão.
- `invalidated`: registro invalidado, preservado para auditoria.

## Uso
```powershell
python scripts/outcome_engine.py
python scripts/outcome_engine.py architecture/outcome_records.example.json --output outcome-report.json
python -m unittest tests.test_outcome_engine -v
```
A saída não sobrescreve relatório existente.

## Campos essenciais
Cada registro liga `record_id` a `proposal_id` e opcionalmente `decision_id`; descreve baseline, métrica, unidade, previsão, janela, valor observado, fonte, nível de evidência, confiança, efeitos colaterais e custo de oportunidade.

## Regras de interpretação
- Desvio = observado menos esperado. Percentual só é calculado quando a previsão é diferente de zero.
- Registros planejados nunca contam como medidos.
- Não comparar unidades ou métricas incompatíveis.
- Baseline ausente ou mal descrito reduz a força da interpretação.
- Resultado observado não equivale a resultado confirmado.
- Uma diferença temporal não prova causalidade nem que a intervenção foi responsável.
- Efeitos colaterais e custo de oportunidade devem ser avaliados separadamente.
- Nenhum peso do motor de decisão é ajustado automaticamente.

## Limites
O motor é determinístico e analisa dados fornecidos. Não coleta dados, não verifica a autenticidade da fonte, não estima causalidade e não altera decisões ou propostas. Revisão humana continua obrigatória.
