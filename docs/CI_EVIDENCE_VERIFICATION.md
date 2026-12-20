# Verificação de evidências da matriz CI

## Objetivo

O utilitário `scripts/verify_ci_evidence.py` valida um pacote JSON com os metadados de uma execução do workflow `.github/workflows/validate.yml`. Ele exige a matriz exata de seis combinações de sistema operacional e Python, todas concluídas com sucesso, além dos seis artefatos correspondentes vinculados ao mesmo ID de execução.

## Uso

~~~bash
python scripts/verify_ci_evidence.py ci-evidence.json
python scripts/verify_ci_evidence.py ci-evidence.json --output dist/ci-evidence-verification.json
~~~

O pacote de entrada deve seguir o schema 1.0, declarar o repositório `vsspvinicius/evolucao-absoluta`, uma execução `push` na branch `main`, o caminho exato do workflow, os seis jobs esperados e os seis artefatos. Cada artefato precisa conter ID único, nome esperado, `expired: false` e `workflow_run_id` igual ao ID da execução.

## Significado do resultado

O resultado `CI_MATRIX_VERIFIED_NOT_VERSION_APPROVED` significa apenas que os dados fornecidos satisfazem os critérios estruturais e de estado definidos pelo verificador. Não significa que a origem do JSON foi autenticada, que os artefatos foram baixados e verificados, que a versão foi aprovada por uma pessoa ou que o agente passou em avaliação comportamental.

## Coleta

Os dados devem ser obtidos diretamente dos endpoints oficiais de workflow run, jobs e artifacts da API do GitHub. Conferir que todos os artefatos pertencem ao mesmo run e não estão expirados. Não preencher campos por inferência nem reaproveitar dados de execuções diferentes.

## Limitações

- O verificador não chama a API do GitHub e não autentica o pacote recebido.
- A identidade do commit é estrutural; a autenticidade exige proveniência/attestation verificada por ferramenta apropriada.
- Os artefatos têm retenção finita na configuração atual da CI.
- A aprovação de baseline continua sendo uma decisão humana explícita e separada.
