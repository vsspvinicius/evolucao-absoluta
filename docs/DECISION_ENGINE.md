# Motor de decisão e alocação de recursos — V11.3.0

## Objetivo
Transformar uma lista explícita de propostas de melhoria em um ranking orientativo e em uma sugestão de portfólio que respeita orçamento de esforço e dependências.

## Entrada
Use JSON com:
- `schema_version`: atualmente `1.0`;
- `budget`: unidades inteiras de esforço disponíveis;
- `proposals`: lista de propostas.

Cada proposta exige ID único, título e notas inteiras de 1 a 5 para impacto, urgência, confiança, alavancagem, alinhamento estratégico, esforço e risco. Status permitido: `ready`, `blocked` ou `authorization_required`. `depends_on` lista IDs de outras propostas que precisam estar no portfólio.

O exemplo está em `architecture/improvement_proposals.example.json`.

## Modelo de pontuação
Valor ponderado:
- impacto: 30%;
- urgência: 20%;
- confiança: 15%;
- alavancagem: 15%;
- alinhamento estratégico: 20%.

Pontuação orientativa = valor ponderado ÷ (0,5 + esforço/5) × (1 − (risco−1)×0,10).

Os pesos são uma convenção inicial, não uma verdade universal. Ajustes devem ser versionados e testados.

## Seleção do portfólio
O motor examina combinações de propostas elegíveis e escolhe a combinação com maior soma de pontuação dentro do orçamento, respeitando dependências. Empates favorecem menor esforço total. O limite de 20 propostas mantém a busca exata previsível.

Propostas bloqueadas ou que exigem autorização nunca entram no portfólio. A ferramenta não executa nenhuma proposta.

## Execução
Na raiz do repositório:

```powershell
python scripts/decision_engine.py
```

Com arquivo próprio:

```powershell
python scripts/decision_engine.py minha-lista.json
```

Para salvar relatório sem sobrescrever:

```powershell
python scripts/decision_engine.py minha-lista.json --output relatorio.json
```

## Governança
- Pontuações são entradas humanas; o motor não as verifica como fatos.
- Confiança baixa deve reduzir a prioridade e pode justificar pesquisa ou experimento antes da implementação.
- Risco e autorização são dimensões distintas: risco alto não autoriza uma ação.
- O motor não altera o inventário arquitetural, não executa ações externas e não substitui aprovação humana.
- O resultado não é previsão de ROI nem garantia de sucesso.

## Testes
A suíte cobre orçamento, dependências, ciclos, entradas inválidas, limites de escala e exclusão de propostas sem autorização. Os testes unitários verificam a implementação do algoritmo, não a qualidade das notas fornecidas nem resultados reais de negócio.
