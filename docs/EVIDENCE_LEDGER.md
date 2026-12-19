# Livro-razão de evidências (V11.0.9)

## Finalidade
O livro-razão organiza os registros de evidência em uma sequência encadeada por SHA-256. Cada evento inclui identidade do caso, execução, referência do arquivo, digest da evidência e contexto de versão disponível. O hash de cada evento incorpora o hash do evento anterior.

## Criar
Depois de concluir a captura e a auditoria estrutural:

```powershell
python scripts/audit_behavioral_evidence.py behavioral-results.json --evidence-dir behavioral-evidence --strict
python scripts/evidence_ledger.py create behavioral-results.json --evidence-dir behavioral-evidence --output behavioral-ledger.json
```

O comando de criação recusa sobrescrever um ledger existente. Guarde o ledger como artefato separado. Se houver novas execuções, crie um novo ledger com outro nome, em vez de reescrever o anterior.

## Verificar
```powershell
python scripts/evidence_ledger.py verify behavioral-ledger.json behavioral-results.json --evidence-dir behavioral-evidence
```

A verificação confere sequência, encadeamento, hash de cada evento, correspondência com os registros e integridade atual dos arquivos de evidência.

## Próxima camada: âncora de integridade
A V11.1.0 adiciona uma âncora para registrar o SHA-256 do arquivo ledger, seu head_hash e event_count. Consulte [Âncoras de integridade](EVIDENCE_ANCHORS.md) para criação, verificação e preservação independente.

## Limites
A cadeia é tamper-evident, não uma assinatura digital. Alguém que consiga reescrever todo o ledger pode recalcular todos os hashes. O ledger não prova que o modelo declarado foi realmente executado, não garante autoria, não certifica a qualidade da resposta e não substitui avaliação humana. Um resultado CLEAN significa apenas que a cadeia e os arquivos correspondem aos hashes verificados.
