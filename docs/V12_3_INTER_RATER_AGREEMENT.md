# V12.3 — Concordância entre avaliadores

## Objetivo

Comparar duas avaliações independentes antes de revelar a identidade das versões. O relatório mede consistência entre avaliadores; não determina qual nota está correta.

## Métricas

- Concordância exata por dimensão.
- Kappa ponderado linear e quadrático para as escalas ordinais 0–2.
- Diferença absoluta média por dimensão.
- Cohen kappa e concordância exata para falhas críticas.
- Matriz de confusão por dimensão e para falhas críticas.
- Lista de itens e dimensões divergentes para adjudicação humana.

Kappa pode ser indefinido em distribuições degeneradas; nesses casos o relatório apresenta null, nunca substitui por zero.

## Execução

Com pacote e dois formulários preenchidos separadamente:

```powershell
python scripts/compare_blind_evaluators.py --packet blind/packet.json --evaluator-a blind/scores-evaluator-A.json --evaluator-b blind/scores-evaluator-B.json --output blind/agreement-report.json
```

O relatório mantém os IDs cegos e não precisa da chave privada. Faça a comparação antes de abrir a identidade das versões.

## Protocolo de divergência

1. Preserve os dois arquivos originais sem alteração.
2. Examine a lista de divergências e as justificativas dos dois avaliadores.
3. Um terceiro revisor, sem acesso à chave, pode adjudicar cada item.
4. Registre nota original A, nota original B, nota adjudicada e justificativa.
5. Não substitua nem apague as avaliações independentes.
6. Só depois de congelar a adjudicação, abra a chave privada para associar as notas às versões.

## Limites

- Kappa e concordância são medidas de consistência, não de verdade ou validade.
- A prevalência das categorias influencia kappa; distribuições extremas podem torná-lo indefinido ou pouco informativo.
- Dois avaliadores e uma bateria fornecem evidência descritiva limitada.
- Não existe limiar universal que transforme concordância em aprovação. O relatório não aprova nem promove prompts.
- Não use os coeficientes para ocultar divergência em falhas críticas: qualquer desacordo crítico exige revisão humana.
