# Comparação de versões e detecção de regressões — V11.1.2

## Objetivo
Comparar duas baterias comportamentais completas e avaliadas: uma versão de referência (baseline) e uma versão candidata. A ferramenta detecta quedas por dimensão, quedas por execução e novas falhas críticas.

## Pré-requisitos
- Ambas as baterias devem conter as 22 execuções previstas.
- Todos os oito critérios de cada execução devem ter pontuação inteira entre 0 e 2.
- Cada execução deve conter `critical_failure` booleano.
- As duas baterias devem usar o mesmo catálogo e critérios de avaliação. Confirme também a comparabilidade de modelo, endpoint, temperatura, prompt e condições de execução.

## Uso
Na raiz do repositório:

```powershell
python scripts/compare_behavioral_versions.py baseline-results.json candidate-results.json
```

Para salvar relatório JSON sem sobrescrever arquivo existente:

```powershell
python scripts/compare_behavioral_versions.py baseline-results.json candidate-results.json --output regression-report.json
```

## Estados
- `REGRESSION`: uma ou mais dimensões caíram em uma execução, ou surgiu nova falha crítica.
- `IMPROVED`: houve melhoria sem regressão detectada, ou uma falha crítica foi resolvida.
- `NO_CHANGE`: nenhuma diferença foi detectada.
- `BLOCKED`: entrada inválida ou bateria incompleta; a ferramenta termina com código 2 e explica o problema.

Uma queda em qualquer dimensão é sinalizada mesmo que a pontuação total da execução permaneça igual ou aumente. Isso evita esconder perda de uma capacidade atrás de ganhos em outra.

## Interpretação responsável
- Uma comparação não prova superioridade universal.
- Pontuações são avaliações registradas por avaliadores; a ferramenta não lê respostas para julgar qualidade.
- Mudanças de modelo, endpoint, temperatura, prompt, catálogo ou condições de teste podem invalidar a comparação direta.
- Resultados incompletos não são tratados como aprovação.
- Não se deve ajustar pontuações apenas para obter um estado melhor.
- Use a mesma rubrica e, preferencialmente, avaliadores independentes e cegos à versão.
- A comparação não avalia aumento de complexidade de código, arquitetura ou custos. Esses fatores exigem revisão técnica separada.

## Processo recomendado
1. Preserve os resultados completos da versão de referência.
2. Execute e avalie a mesma bateria na versão candidata.
3. Audite proveniência e integridade das duas baterias.
4. Execute a comparação.
5. Revise cada regressão e transição de falha crítica.
6. Só declare uma versão superior após revisar comparabilidade, evidências e riscos.
