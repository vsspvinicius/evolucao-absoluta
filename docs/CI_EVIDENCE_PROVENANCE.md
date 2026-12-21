# Verificação de proveniência criptográfica das evidências

## Geração

O workflow `.github/workflows/ci-evidence.yml` gera attestation SLSA para `ci-evidence.json`, `ci-verification.json`, `ci-provenance.json` e `artifact-digest-verification.json` usando `actions/attest@v4`. O workflow recebe permissões explícitas `id-token: write`, `attestations: write` e `artifact-metadata: write`, além de leitura de Actions e conteúdo.

O código executado pelo workflow de pós-execução é obtido da branch padrão, não do SHA do workflow que disparou o evento `workflow_run`. O SHA da execução original é coletado da API e preservado dentro de `ci-evidence.json`. Isso evita executar scripts provenientes do commit que está sendo analisado com acesso ao token do coletor.

## Verificação

`scripts/verify_artifact_attestation.py` chama o GitHub CLI sem shell, exige versão 2.102.0 ou superior e valida cada arquivo com:
- repositório esperado;
- identidade exata do workflow signer;
- ref de origem `refs/heads/main`;
- verificação criptográfica de attestation via `gh attestation verify`.

A versão mínima é uma barreira contra versões afetadas por advisories de correspondência permissiva do signer workflow e comparação insensível a maiúsculas/minúsculas do source ref. Se a versão não puder ser identificada, estiver abaixo do mínimo, o arquivo faltar ou a verificação falhar, o processo encerra com erro.

## Arquivos publicados

O artifact de evidências contém:
- `ci-evidence.json`: dados coletados da execução original;
- `ci-provenance.json`: registro de commit, run, artifacts e hashes dos relatórios, incluindo verificação dos ZIPs;
- `artifact-digest-verification.json`: SHA-256 recalculado sobre os bytes baixados dos seis ZIPs;
- `ci-verification.json`: verificação estrutural dos seis jobs e seis artifacts;
- `attestation-verification.json`: relatório da verificação de proveniência e identidade.

## Limites

- A attestation vincula criptograficamente o digest do relatório ao workflow que o produziu; não prova que a lógica do coletor está livre de defeitos.
- O signer workflow executa código da branch padrão. O SHA do run original permanece como dado do relatório, não como source ref do signer.
- A assinatura não valida a semântica do relatório nem substitui avaliação comportamental do agente.
- O workflow de pós-execução ainda precisa ser executado com sucesso no GitHub Actions para comprovar a integração real.
- A segurança também depende das proteções de branch, revisão de mudanças e controle de quem pode publicar na branch padrão.

## Uso local

```bash
python scripts/verify_artifact_attestation.py dist/ci-evidence.json dist/ci-verification.json dist/ci-provenance.json dist/artifact-digest-verification.json --repo vsspvinicius/evolucao-absoluta --signer-workflow vsspvinicius/evolucao-absoluta/.github/workflows/ci-evidence.yml --source-ref refs/heads/main
```

O usuário precisa estar autenticado no GitHub CLI e ter acesso de leitura às attestations. O script nunca recebe token como argumento nem o grava no relatório.


### Validação reforçada do relatório de ZIPs

O registro rejeita IDs booleanos ou inválidos, digests ausentes/malformados, IDs duplicados, artifacts fora da execução e qualquer divergência entre o SHA-256 recalculado e o digest publicado pela API. O teste do verificador de attestations confirma que cada relatório do pacote (incluindo o relatório dos ZIPs) é submetido individualmente à verificação de identidade e assinatura.
