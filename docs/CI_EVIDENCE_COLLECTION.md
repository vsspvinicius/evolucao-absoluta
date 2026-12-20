# Coleta automática de evidências da CI

## Objetivo

`scripts/collect_ci_evidence.py` consulta a API REST oficial do GitHub Actions, coleta metadados da execução, jobs e artefatos e passa o pacote ao verificador estrito `scripts/verify_ci_evidence.py`. O coletor não altera workflows, não baixa nem executa artefatos e não aprova versões.

## Uso

```bash
python scripts/collect_ci_evidence.py --commit <SHA_COMPLETO> --output dist/ci-evidence.json
python scripts/collect_ci_evidence.py --run-id <ID> --output dist/ci-evidence.json
python scripts/verify_ci_evidence.py dist/ci-evidence.json
```

É obrigatório informar exatamente um seletor. O coletor só aceita execução `push` na branch `main`, no caminho de workflow esperado, concluída com sucesso. A seleção por commit exige uma única execução correspondente. Jobs e artifacts são paginados; ausência, duplicidade, expiração, falha ou divergência é rejeitada pelo verificador existente.

## Autenticação e privacidade

Para repositório público, a API pode permitir leitura sem token, sujeita a limites de taxa. Opcionalmente, use `GITHUB_TOKEN` ou `GH_TOKEN` com permissão mínima de leitura de Actions. O token é lido do ambiente, nunca é argumento de linha de comando, não é gravado no JSON e não é impresso. Não inclua tokens em arquivos, logs ou commits.

## Resultado e limites

A saída `CI_MATRIX_VERIFIED_NOT_VERSION_APPROVED` comprova somente que a resposta coletada da API satisfaz os critérios estruturais da matriz no momento da consulta. O pacote JSON salvo não é, por si só, uma attestation assinada. O coletor não autentica conteúdo baixado, não verifica a proveniência criptográfica de artifacts, não aprova releases e não substitui avaliação comportamental independente. Execuções pendentes, falhas de API e dados incompletos terminam com código 2 e não geram status de aprovação.

## Testes

`tests/test_collect_ci_evidence.py` usa respostas simuladas; os testes não fazem chamadas de rede nem demonstram disponibilidade real da API.
