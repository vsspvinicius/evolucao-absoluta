# Automação pós-execução de evidências CI

## Fluxo

O workflow `.github/workflows/ci-evidence.yml` é acionado pelo evento `workflow_run: completed` do workflow `Repository checks`. O job só prossegue quando a execução de origem:
- terminou com `success`;
- foi iniciada por `push` na branch `main`;
- corresponde ao workflow `.github/workflows/validate.yml`;
- pertence ao mesmo repositório.

O job faz checkout do SHA exato que foi validado, com persistência de credenciais desativada. Usa token efêmero `github.token` com permissões somente de leitura de Actions e conteúdo. O coletor consulta a API, produz `ci-evidence.json`, e o verificador independente gera `ci-verification.json`. Os dois arquivos são publicados como artifact separado, identificado pelo ID da execução original.

## Fronteiras de confiança

O workflow de pós-execução não baixa nem executa os artifacts produzidos pela matriz. Ele consulta metadados da API e valida os seis nomes/estados de jobs e artifacts e o vínculo com a execução. Isso reduz a superfície de ataque e mantém a cadeia de evidências separada do pacote portátil.

O evento `workflow_run` tem permissões próprias e exige cautela. O workflow aplica filtros explícitos para execução bem-sucedida, evento push, branch main, workflow esperado e mesmo repositório. O checkout aponta para o SHA da execução validada, não para uma referência fornecida pelo conteúdo de um artifact. Não há execução de scripts baixados de artifacts nem uso de credenciais persistentes.

## Limitações

- O relatório comprova a validação estrutural dos metadados obtidos da API, não a integridade do conteúdo interno de cada ZIP.
- O artifact de evidência é um registro operacional, não uma attestation criptográfica independente.
- O workflow não promove versões, cria tags ou publica releases.
- Uma execução de PR, falha, cancelada ou de outro repositório é ignorada.
- Testes estáticos verificam o contrato textual do workflow; a validação real depende da execução no GitHub Actions.

## Resultado esperado

Após uma execução elegível de `Repository checks`, deve aparecer um artifact `ci-evidence-run-<run_id>` contendo:
- `ci-evidence.json`: pacote coletado da API;
- `ci-verification.json`: resultado do verificador independente.

O estado `CI_MATRIX_VERIFIED_NOT_VERSION_APPROVED` nunca equivale à aprovação de uma versão estável.
