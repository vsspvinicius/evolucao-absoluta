# Registro de proveniência por execução — V12.13.5

O coletor preserva o campo `digest` SHA-256 retornado pela API REST do GitHub para cada ZIP de artifact. O verificador rejeita digest ausente ou malformado.

`scripts/build_provenance_record.py` cria `ci-provenance.json`, vinculando repositório, commit, execução, workflow, seis IDs e digests de artifacts e hashes dos relatórios de evidência/verificação. O workflow assina também esse registro e verifica a identidade do signer antes de publicar o conjunto.

## Estados e limites

`PROVENANCE_RECORDED_NOT_RELEASE_APPROVED` significa apenas que o registro foi montado com vínculos estruturais válidos. Não aprova release nem comportamento do agente.

O digest da API identifica o ZIP armazenado no GitHub; esta etapa ainda não baixa o arquivo para recalcular o digest. A attestation autentica a proveniência dos relatórios/registro, não a semântica dos dados. Baseline autenticada e ledger histórico encadeado permanecem pendentes.

## Execução local

```bash
python scripts/build_provenance_record.py dist/ci-evidence.json dist/ci-verification.json --output dist/ci-provenance.json
```
