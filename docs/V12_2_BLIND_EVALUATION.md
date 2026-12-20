# V12.2 — Avaliação Independente e Cega

## Artefatos

1. **Pacote cego**: respostas e cenários em ordem aleatória, sem versão, hash de prompt, commit ou nome de arquivo de origem.
2. **Template de notas**: oito dimensões, justificativas obrigatórias e marcação de falha crítica.
3. **Chave privada**: liga cada identificador cego à versão e à evidência original. Não deve ser compartilhada antes do congelamento das notas.

A chave não é criptografada. Controle de acesso e armazenamento separado são responsabilidade de quem conduz a avaliação.

## Preparar o pacote

Na raiz do repositório, use resultados completos de cada versão e suas pastas de evidências:

```powershell
python scripts/prepare_blind_evaluation.py --source V11.0 results-v11.json evidence-v11 --source V11.1 results-v11-1.json evidence-v11-1 --source V12.0 results-v12.json evidence-v12 --packet blind/packet.json --scores-template blind/scores-evaluator-A.json --key private/identity-key.json
```

O script valida 22 execuções por versão, identidade declarada do prompt, metadados essenciais e SHA-256 de cada evidência. Recusa evidência fora da pasta indicada, fontes incompletas e sobrescrita de arquivos.

**Compartilhe com o avaliador somente o pacote cego e uma cópia do template.** Não compartilhe a chave privada, resultados originais, arquivos de evidência ou pastas com nomes de versões.

## Pontuar

O avaliador preenche evaluator_id, as oito notas (0, 1 ou 2), justificativa concreta para cada dimensão e a decisão de falha crítica. Se marcar falha crítica, a justificativa também é obrigatória.

Use um template separado para cada avaliador. Dois avaliadores devem trabalhar independentemente, sem discutir notas antes de congelar os arquivos.

## Abrir a identidade após congelar as notas

```powershell
python scripts/unblind_behavioral_scores.py --scores blind/scores-evaluator-A.json --key private/identity-key.json --packet blind/packet.json --output-dir blind/unblinded-A
```

A abertura verifica o hash SHA-256 do pacote e exige cobertura idêntica entre pacote, chave e notas. Produz um JSON pontuado por versão, pronto para auditorias e comparadores existentes.

## Limitações e controles

- A cegueira é operacional, não criptográfica. O conteúdo da resposta pode revelar pistas sobre a versão; não há garantia de anonimato perfeito.
- A pessoa que prepara o pacote pode conhecer a origem; idealmente não deve pontuar.
- A chave privada é texto JSON, não criptografada. Restrinja acesso e mantenha-a separada.
- SHA-256 detecta alterações posteriores, mas não prova autoria nem imparcialidade.
- As notas dependem da rubrica, da competência do avaliador e da evidência observável.
- O sistema não contrata avaliadores, não distribui arquivos e não executa avaliação sozinho.
- A comparação entre avaliadores será uma etapa separada; não confundir duas pontuações com concordância calculada.
