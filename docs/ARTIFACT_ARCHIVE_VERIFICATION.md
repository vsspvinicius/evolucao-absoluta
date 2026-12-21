# Verificação dos ZIPs de artifacts — V12.13.6

O verificador baixa os seis ZIPs da matriz, recalcula SHA-256 sobre os bytes recebidos e compara com o digest retornado pela API do GitHub.

## Proteções
- URL de download construída a partir do ID numérico e endpoint oficial.
- Redirecionamentos apenas por HTTPS para hosts GitHub de armazenamento; Authorization e Cookie são removidos usando a API compatível de urllib Request.
- Limite de 250 MiB por ZIP, 500 MiB expandidos, 10.000 entradas e razão máxima de compressão 1.000.
- Rejeita caminhos absolutos, traversal, links simbólicos e ZIP malformado.
- Não extrai nem executa conteúdo; falha fechada se um dos seis ZIPs falhar.

## Uso
```bash
GITHUB_TOKEN=... python scripts/verify_artifact_archives.py dist/ci-evidence.json --output-dir dist/artifacts --report dist/artifact-digest-verification.json
```

O estado ARTIFACT_ARCHIVES_VERIFIED comprova correspondência dos bytes com o digest e conformidade estrutural básica. Não aprova semântica, agente ou release.


## Hardening adicional

Falhas durante o download removem somente o arquivo criado pela tentativa atual. Um destino que já existia é preservado. Os testes também validam essa proteção e a sintaxe do teste de digest inválido.


### Endurecimento adicional de estrutura

- Rejeita segmentos de caminho vazios e `.`, além de traversal, caminhos absolutos, drives Windows e links simbólicos.
- Rejeita nomes de entradas ZIP duplicados.
- Valida `Content-Length` antes de iniciar a gravação e remove somente arquivos parciais criados pela tentativa atual.
- Valida SHA-40 do commit e exige exatamente os seis nomes de artifacts da matriz Ubuntu/Windows/macOS com Python 3.10/3.13.
- Essas verificações são cobertas por testes offline; a confirmação da CI para os commits mais recentes ainda é necessária.


### Pré-validação integral da matriz

Antes de qualquer download, o verificador valida os seis metadados, IDs, nomes, vínculo à execução, expiração e formato de digest. Só inicia a rede quando todos os seis correspondem exatamente à matriz esperada. Assim, um item inválido no final da lista não provoca downloads parciais dos itens anteriores.
