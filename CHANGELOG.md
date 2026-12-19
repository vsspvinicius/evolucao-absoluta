# Changelog

## [11.2.0] - 2026-12-18
- Adicionado inventário arquitetural com 12 capacidades, IDs estáveis, responsabilidades, requisitos, criticidade, dependências e casos de teste associados.
- Adicionado auditor estrutural para detectar IDs duplicados, dependências inexistentes, ciclos e referências de teste inválidas.
- Incluída análise de dependentes diretos e impacto transitivo para avaliar consequências de alterações.
- Incluídos indicadores simples de escala e alertas para revisão humana de redundância/cobertura.
- Adicionados nove testes unitários e documentação.
- Todas as capacidades do inventário permanecem como especificadas; mapeamento de testes não equivale a validação comportamental.
- A auditoria não substitui revisão semântica humana nem mede integralmente a complexidade do sistema.

## [11.1.2] - 2026-12-18
- Adicionado comparador de duas baterias comportamentais completas e pontuadas.
- Comparação por execução, oito dimensões, pontuação total e falhas críticas.
- Qualquer queda em dimensão é sinalizada como regressão, mesmo se o total não cair.
- Nova falha crítica também sinaliza regressão; falha crítica resolvida pode ser registrada como melhoria.
- Entradas incompletas, duplicadas ou com pontuações inválidas são bloqueadas.
- Adicionados dez testes unitários e documentação de interpretação/comparabilidade.
- Não declara superioridade universal e não substitui revisão técnica de arquitetura, custos ou complexidade.

## [11.1.1] - 2026-12-18
- Executor passa a registrar proveniência completa por evidência: hashes do prompt e catálogo, commit declarado, modelo/versão, plataforma e timestamp.
- Configuração de retomada passa a incluir commit declarado e rejeita checkpoints com configuração incompatível.
- Adicionado auditor somente leitura para comparar hashes locais, metadados do ambiente e evidências individuais.
- Incluída opção para comparar o commit declarado com o HEAD Git local.
- Adicionados oito testes unitários de proveniência.
- Evidências anteriores sem os novos metadados permanecem históricas e não devem ser editadas para simular proveniência.

## [11.1.0] - 2026-12-18
- Adicionado criador/verificador de âncoras de integridade para ledgers de evidências.
- Âncora registra SHA-256 do ledger, head_hash, event_count, timestamp UTC e commit opcional declarado.
- Criação exclusiva impede sobrescrita; verificação confere integridade, metadados e referência relativa confinada.
- Documentados modelos de confiança e limites de autenticidade; nenhuma assinatura digital é simulada.

## [11.0.9] - [11.0.4]
- Adicionados livro-razão de evidências, auditorias, executor comportamental, retomada incremental e testes automatizados.

## V11.0.3 — Avaliação comportamental reproduzível
- Catálogo JSON de 14 cenários, template de resultados e avaliador local.

## V11.0.2 — Recuperação histórica e protocolo comportamental
- Registro de proveniência da V10, reconstrução técnica não literal e testes comportamentais.

## V11.0.1 — Verificação estática
- Script de validação do repositório e workflow GitHub Actions.

## V11.0.0 — Inteligência autoverificável e autocorretiva
- Ciclo de produção, inspeção, correção e reinspeção.

## V10.0.0 — Arquitetura evolutiva integrada
- Núcleo central de coordenação.
