# Sistema de oportunidades e diagnóstico de gargalos — V11.4.0

## Objetivo
Organizar evidências e hipóteses, analisar alavancagem estrutural do inventário e transformar oportunidades explicitamente descritas em propostas compatíveis com o motor de decisão V11.3.0.

## Fluxo
1. Registrar observações com tipo de evidência, fonte, confiança e capacidades afetadas.
2. Registrar oportunidades ligadas a uma ou mais observações.
3. Descrever problema, hipótese de causa e mudança proposta separadamente.
4. Validar referências e classificações.
5. Calcular a alavancagem estrutural no grafo de capacidades.
6. Gerar relatório para revisão humana e JSON compatível com V11.3.0.
7. Executar o motor de decisão separadamente, após revisar as notas e orçamento.

## Tipos de evidência
- `observed`: observação factual com fonte identificada.
- `external_source`: evidência obtida de fonte externa, com referência descrita.
- `test_result`: resultado de teste com fonte/registro identificável.
- `hypothesis`: explicação ou possibilidade ainda não comprovada.

A confiança da proposta é limitada pelo menor valor entre a confiança informada para a proposta e a confiança das observações que a sustentam. Hipóteses geram alertas e nunca são reclassificadas como fatos.

## Causa-raiz
O campo `cause_hypothesis` é explicitamente uma hipótese. O motor não executa análise causal nem conclui que correlação demonstra causa. Uma causa deve ser testada com evidência apropriada antes de orientar mudança de alto impacto.

## Alavancagem estrutural versus gargalo real
O relatório calcula quantas capacidades dependem transitivamente de cada capacidade. Isso identifica posições estruturalmente influentes no grafo. Não mede latência, taxa de falha, fila, custo, capacidade de processamento nem desempenho em produção. Portanto, não deve ser descrito como gargalo operacional observado.

## Entrada
Exemplo em `architecture/opportunity_diagnostic.example.json`. Campos principais:
- `schema_version`: `1.0`;
- `budget`: orçamento inteiro encaminhado ao motor de decisão;
- `observations`: ID, statement, evidence_type, source, confidence e affected_capabilities;
- `opportunities`: ID, title, problem_statement, cause_hypothesis, proposed_change, trigger_observation_ids, sete notas de 1 a 5, status e dependências.

## Execução
Na raiz do repositório:

```powershell
python scripts/opportunity_engine.py
python scripts/decision_engine.py opportunity-proposals.json
```

Para usar arquivos próprios:

```powershell
python scripts/opportunity_engine.py meu-diagnostico.json --output relatorio.json --proposals-output propostas.json
python scripts/decision_engine.py propostas.json
```

Os arquivos de saída são criados sem sobrescrever arquivos existentes.

## Limites e governança
- O sistema organiza dados fornecidos; não pesquisa a internet nem descobre fatos autonomamente.
- Não inventa fontes nem pontuações; notas de impacto, urgência, alavancagem, esforço, risco e alinhamento são avaliações humanas.
- Não promove hipóteses a fatos.
- Não executa oportunidades, altera capacidades ou modifica sistemas externos.
- Não concede permissões; itens com status `authorization_required` continuam fora da seleção do motor de decisão.
- Saídas exigem revisão humana antes de decisões ou execução.

## Testes
A suíte verifica proveniência mínima, confiança conservadora, IDs, referências, tipos de evidência, integridade do grafo, compatibilidade com V11.3.0 e distinção entre alavancagem estrutural e gargalo operacional.
