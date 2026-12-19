# Auditoria da arquitetura e inventário de capacidades — V11.2.0

## Objetivo
A V11.2.0 adiciona uma visão explícita das capacidades do EVOLUÇÃO ABSOLUTA, suas responsabilidades, requisitos, dependências e casos de teste associados. O objetivo é apoiar decisões arquiteturais e reduzir regressões e crescimento desnecessário.

## Inventário
O arquivo `architecture/capability_map.json` contém:
- IDs estáveis CAP-001 a CAP-012;
- nome, módulo e responsabilidade;
- estado de maturidade declarado;
- criticidade;
- requisitos;
- dependências;
- casos de teste relacionados;
- critérios de aceitação.

Todos os itens iniciais estão como `specified`. Isso representa especificação documental, não prova de implementação ou validação comportamental.

## Auditor
Execute na raiz do repositório:

```powershell
python scripts/audit_architecture.py
```

Para salvar relatório sem sobrescrever:

```powershell
python scripts/audit_architecture.py --output architecture-audit.json
```

## Verificações
- IDs duplicados e campos obrigatórios;
- status e criticidade dentro dos valores permitidos;
- dependências inexistentes;
- ciclos no grafo;
- referências a casos de teste inexistentes;
- capacidades sem mapeamento de testes;
- responsabilidades textualmente idênticas;
- número de dependências diretas e indicadores simples de escala;
- dependentes diretos e impacto transitivo de cada capacidade.

## Como interpretar
- `CLEAN`: sem problemas estruturais detectados pelas regras implementadas.
- `REVIEW_REQUIRED`: sem bloqueios estruturais, mas com avisos para revisão humana.
- `BLOCKED`: inventário inválido, dependências quebradas ou ciclos.

## Limites importantes
- O auditor não descobre sozinho sinônimos ou sobreposição semântica; revisão humana é necessária.
- Um vínculo com B01–B14 representa cobertura pretendida, não aprovação do caso.
- A contagem de dependências não mede toda a complexidade arquitetural.
- O script não altera o inventário e não promove status.
- Não existe comprovação de desempenho real até que as capacidades sejam testadas no ambiente-alvo.

## Processo de evolução recomendado
1. Identificar a capacidade afetada.
2. Ler dependências e impacto transitivo.
3. Formular hipótese e critério de aceitação.
4. Propor a alteração mínima.
5. Executar testes unitários e auditoria estrutural.
6. Comparar comportamento antes/depois quando houver evidências comparáveis.
7. Atualizar inventário, documentação e histórico.
8. Manter status coerente com a evidência disponível.
