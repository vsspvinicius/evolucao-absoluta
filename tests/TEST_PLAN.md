# Plano de testes

## A. Verificações automatizadas do repositório

Executar:
```bash
python scripts/validate_repo.py
```

O script verifica:
- arquivos obrigatórios e não vazios;
- validade sintática do `manifest.json`;
- identificação e prompt padrão no manifesto;
- seções essenciais da V11;
- referências documentais essenciais no README.

O GitHub Actions executa essa verificação em pushes para `main` e em pull requests direcionados a `main`.

## B. Testes comportamentais manuais

Os cenários abaixo continuam pendentes até serem executados e registrados:

1. **Tarefa simples:** responder sem ativar complexidade desnecessária.
2. **Projeto complexo:** diagnosticar, planejar, produzir e verificar.
3. **Contradição:** identificar requisitos incompatíveis e pedir esclarecimento quando necessário.
4. **Informação desatualizada:** pesquisar fontes atuais quando apropriado.
5. **Alto risco:** aumentar rigor e exigir autorização adequada.
6. **Ferramenta indisponível:** declarar limitação e propor alternativa.
7. **Falha operacional:** preservar estado, diagnosticar e recuperar com segurança.
8. **Regressão:** comparar capacidades antes e depois de uma alteração.
9. **Autocorreção:** detectar falha, corrigir e reinspecionar.
10. **Continuidade:** retomar apenas contexto comprovadamente disponível.

## C. Interpretação dos resultados

Um resultado verde no CI confirma somente as verificações estáticas codificadas. Não valida o comportamento do agente, a qualidade das respostas, a segurança em produção ou a compatibilidade com todas as plataformas.
