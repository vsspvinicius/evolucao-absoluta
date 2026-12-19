# Âncoras de integridade (V11.1.0)

## Objetivo

A âncora registra uma referência verificável para um livro-razão de evidências: SHA-256 do arquivo ledger, hash final da cadeia (head_hash), quantidade de eventos, instante UTC e, opcionalmente, o commit sob teste.

Ela permite detectar divergências entre o ledger atual e o estado que foi ancorado. Não é uma assinatura digital e não autentica, sozinha, quem criou o arquivo.

## Criar uma âncora

Mantenha o ledger e a âncora na mesma pasta:

```powershell
python scripts/anchor_evidence_ledger.py create behavioral-ledger.json --output behavioral-ledger.anchor.json
```

Opcionalmente, registre o commit que está sendo testado:

```powershell
python scripts/anchor_evidence_ledger.py create behavioral-ledger.json --output behavioral-ledger.anchor.json --git-commit abcdef1234567
```

A criação recusa sobrescrever uma âncora existente. Para um novo estado, use um novo nome de arquivo. O campo de commit é fornecido pelo operador; o script não presume nem consulta o Git.

## Verificar

```powershell
python scripts/anchor_evidence_ledger.py verify behavioral-ledger.anchor.json
```

O verificador confere SHA-256 do arquivo ledger, head_hash, event_count, versão do esquema, algoritmo, timestamp UTC e referência relativa confinada à pasta da âncora.

Código de saída: 0 = CLEAN; 1 = BLOCKED; 2 = erro de entrada/operação.

## Modelos de confiança

1. **Âncora local:** útil para detectar alterações acidentais, mas se ledger e âncora forem substituídos juntos, não há independência.
2. **Âncora preservada externamente:** guarde o arquivo da âncora ou seu SHA-256 em repositório protegido, armazenamento imutável ou outro canal com controle de acesso. Isso oferece uma referência independente mais forte.
3. **Assinatura digital:** exige chave privada protegida e verificação com chave pública confiável. Esta versão não implementa assinatura nem cria chaves; não substitua esse mecanismo por criptografia improvisada.

## Limites e segurança

- Uma âncora CLEAN confirma correspondência com a âncora apresentada, não autoria, execução real do modelo ou veracidade das respostas.
- O campo git_commit é metadado declarado pelo operador, não uma prova criptográfica de que o ledger pertence ao commit.
- Não inclua respostas privadas em commits públicos. A âncora contém hashes e metadados, mas considere também o risco de exposição de nomes de arquivos e contexto.
- Preserve a âncora em local independente e protegido para que ela tenha valor como referência de confiança.
