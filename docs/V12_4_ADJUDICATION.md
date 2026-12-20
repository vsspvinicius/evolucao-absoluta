# V12.4 — Adjudicação e registro de divergências

## Objetivo
Resolver divergências entre duas avaliações independentes por meio de um terceiro revisor, sem revelar a versão do prompt. A adjudicação não substitui nem apaga as notas originais.

## Gerar formulário de adjudicação
~~~powershell
python scripts/adjudicate_blind_evaluations.py template --packet blind/packet.json --evaluator-a blind/scores-evaluator-A.json --evaluator-b blind/scores-evaluator-B.json --output blind/adjudication-template.json
~~~
O template contém somente itens e dimensões discordantes. Se houver desacordo sobre falha crítica, exige decisão explícita e justificativa do terceiro revisor.

## Aplicar a adjudicação
Após o terceiro revisor preencher adjudicator_id, notas e justificativas:
~~~powershell
python scripts/adjudicate_blind_evaluations.py apply --packet blind/packet.json --evaluator-a blind/scores-evaluator-A.json --evaluator-b blind/scores-evaluator-B.json --adjudications blind/adjudication-template.json --output blind/adjudication-report.json
~~~
O relatório contém as duas avaliações originais, a decisão final e justificativas por divergência. Os arquivos originais são preservados. A saída permanece cega e declara ADJUDICATED_BLIND_PENDING_UNBLINDING.

## Regras
1. O terceiro revisor deve ter identidade distinta e não pode consultar a chave privada.
2. Toda divergência deve ser resolvida; não há média automática nem voto por maioria.
3. Toda decisão exige justificativa concreta e referenciada na evidência.
4. Divergência em falha crítica exige decisão explícita true/false e justificativa.
5. Itens sem divergência não entram no formulário; notas iguais são preservadas.
6. Divergências não resolvidas bloqueiam o relatório final.
7. Nunca sobrescrever os formulários originais.
8. A chave só pode ser aberta após congelar avaliações e adjudicação.

## Limites
- A decisão do terceiro revisor continua sendo julgamento humano, não verdade objetiva.
- A ferramenta valida estrutura, cobertura e justificativas não vazias; não comprova que a justificativa é substantivamente correta.
- A identidade das versões permanece cega somente enquanto o terceiro revisor não tiver acesso à chave e aos arquivos de origem.
- O relatório não calcula viés do avaliador, não mede validade da rubrica e não promove versões.
