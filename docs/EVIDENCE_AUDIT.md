# Auditoria de evidências comportamentais

## Objetivo
A V11.0.8 adiciona uma auditoria estrutural, somente leitura, para conferir se os registros de execução correspondem ao catálogo e se os arquivos de evidência permanecem íntegros em relação aos digests SHA-256 registrados.

## Uso
Na raiz do repositório:

```powershell
python scripts/audit_behavioral_evidence.py behavioral-results.json
```

Opções:
- `--catalog`: caminho do catálogo JSON.
- `--evidence-dir`: diretório que contém as evidências.
- `--output`: grava um relatório JSON separado, sem alterar os arquivos auditados.
- `--strict`: retorna código 2 se houver avisos; erros retornam código 1.

## Verificações
- IDs e números de execução esperados; ausências e duplicidades.
- Referências confinadas ao diretório de evidências (proteção contra path traversal).
- Existência e validade JSON dos arquivos.
- SHA-256 atual comparado ao digest armazenado no registro.
- Correspondência de ID, execução, entrada do cenário e modelo.
- Presença de resposta bruta, hash do prompt e timestamp ISO 8601.
- Metadados básicos de proveniência.

Erros bloqueiam a auditoria; avisos identificam proveniência incompleta. A auditoria não altera pontuações, respostas, evidências ou checkpoint.

## Integridade não é autenticidade
O SHA-256 detecta divergência entre um arquivo e o digest que foi registrado. Não prova quem criou o arquivo, se o modelo declarado foi realmente executado, se o endpoint é autêntico, nem se a resposta é verdadeira. Uma pessoa capaz de alterar simultaneamente a evidência e o digest pode recalcular ambos. Para autenticidade forte seriam necessárias assinaturas e uma cadeia de custódia externa.

## Compatibilidade
A partir da V11.0.8, o executor grava `evidence_sha256` no registro e usa referências relativas ao diretório de evidências. Checkpoints antigos sem digest não são aceitos para retomada de registros já existentes: preserve-os como histórico e inicie uma nova bateria para obter evidências com digest, sem editar os arquivos antigos manualmente.

## Limites
Auditoria estrutural não substitui avaliação humana do conteúdo. Um relatório CLEAN significa apenas que os controles implementados não encontraram inconsistências estruturais; não significa que o agente foi aprovado.


## Catálogo dinâmico — atualização B15

O auditor deriva IDs e execuções esperadas diretamente do catálogo vigente, incluindo `critical_repeat`. IDs duplicados ou inválidos e valores não booleanos são rejeitados. Isso evita que o auditor permaneça preso à bateria antiga de 14 cenários.
