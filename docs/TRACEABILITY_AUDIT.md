# Auditoria cruzada da rastreabilidade — V11.5.1

O script `scripts/audit_traceability.py` verifica a consistência referencial entre a matriz histórica, o inventário de capacidades, o catálogo comportamental e os arquivos presentes no repositório.

## Execução
```powershell
python scripts/audit_traceability.py
python -m unittest tests.test_audit_traceability -v
```

## Verificações
- IDs de capacidades da matriz correspondem ao inventário atual, sem duplicatas.
- Cada artefato referenciado existe dentro do repositório.
- Cada ID Bxx existe no catálogo de cenários comportamentais.
- Cada arquivo de teste unitário referenciado existe e segue o padrão `test_*.py`.
- Estados de evidência são reconhecidos e coerentes com as referências disponíveis.
- O estado global permanece pendente enquanto a bateria comportamental real não for demonstrada.

## Limites
A existência de um arquivo de teste não prova que ele passou; a aprovação do CI prova somente o resultado dos testes executados naquele workflow. A auditoria não avalia semanticamente se um artefato implementa de fato a capacidade, não prova causalidade e não valida o comportamento do agente. A revisão humana continua necessária.

## Hardening de caminhos e estrutura
A auditoria rejeita referências de artefatos/testes que escapem da raiz do repositório, inclusive por symlink, além de validar a estrutura das listas e o domínio de confiança do mapeamento. Isso protege o auditor contra referências malformadas e evita que um caminho externo seja aceito como evidência interna.
