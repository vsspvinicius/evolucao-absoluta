# Histórico de versões

- **V1–V3:** análise universal, proatividade, autonomia responsável e inteligência recursiva.
- **V3.1:** metaevolução do objeto e do método de construção.
- **V4:** arquitetura modular, orquestração e governança.
- **V5:** experimentação e validação baseada em evidências.
- **V6:** memória e aprendizagem contínua, respeitando mecanismos disponíveis.
- **V7:** orquestração de ferramentas.
- **V8:** inteligência adaptativa.
- **V9:** otimização sistêmica.
- **V10:** arquitetura evolutiva integrada.
- **V11:** inteligência autoverificável e autocorretiva.
- **V11.0.5–V11.0.9:** executor comportamental, retomada incremental, auditoria de evidências e livro-razão.
- **V11.1.0–V11.1.2:** âncoras, proveniência e comparação de regressões.
- **V11.2.0:** inventário de capacidades, grafo de dependências e auditoria arquitetural.
- **V11.3.0:** motor de decisão e alocação de recursos com seleção de portfólio.
- **V11.4.0:** diagnóstico rastreável de oportunidades, hipóteses e alavancagem estrutural.
- **V11.4.1–V11.5.0:** auditoria evolutiva e matriz de rastreabilidade histórica.
- **V11.5.1:** auditoria cruzada de referências, artefatos e estados de evidência.

Este histórico é um resumo, não substitui prompts integrais de versões anteriores não presentes no repositório.
- **V11.6.0:** registro e análise determinística de resultados previstos versus observados, com proveniência e revisão humana.
- **V11.7.0:** pipeline integrado de diagnóstico de oportunidades, seleção de propostas e análise de resultados, com referências cruzadas e bloqueios por etapa.
- **V11.8.0:** planejador de execução controlada, ordenação por dependências, máquina de estados e validação de referências de autorização/evidência; sem execução externa.
- **V11.9.0:** monitoramento de estados registrados, impacto estrutural em dependentes e recomendações de recuperação sujeitas à autorização humana.
- **V12.0.0:** núcleo de orquestração por missão integra diagnóstico, decisão, resultados, planejamento e monitoramento sem execução externa.

- **V12.1.0:** laboratório de comparação comportamental entre versões e controle de identidade do prompt nas evidências.
- **V12.2.0:** avaliação independente e cega, com pacote anonimizado, chave separada e protocolo de abertura pós-pontuação.
- **V12.3.0:** métricas de concordância entre avaliadores, incluindo kappa ponderado e divergências por dimensão.
- **V12.4.0:** adjudicação cega por terceiro revisor, preservando avaliações originais.
- **V12.4.1:** distribuição portátil, lançadores multiplataforma, CLI unificada, construção de ZIP, documentação de instalação e guias de plataforma.
- **V12.5.0:** geração e verificação independente de SHA-256 para distribuição portátil; CI publica ZIP e checksum juntos. O checksum não autentica sozinho a origem do pacote.

- **V12.6.0 (em validação):** workflow de releases com attestation de proveniência e matriz CI multiplataforma; ainda sem release/tag final aprovada.
- **V12.7.0 (em validação):** modelo de ameaças, fronteiras de confiança, política operacional e gate determinístico de autorização; integração com runtime real pendente.

- **V12.8.0 (em validação):** gateway de ferramentas fail-closed com confirmação humana vinculada a ação/alvo/escopo, integração do gate ao orquestrador e tratamento explícito de resultado incerto após exceção do executor.

- **V12.9.0 (em validação):** auditoria persistente SQLite encadeada por SHA-256, idempotência obrigatória no gateway, snapshot imutável do payload e verificação de integridade.

- **V12.9.1 (em validação):** endurecimento do gateway com registro de adaptadores congelado, auditoria SQLite, idempotência, payload imutável e fila de reconciliação para operações sem evento de verificação independente.


- **V12.10.0 (em validação):** contratos tipados e registro de capacidades de adaptadores, runtime integrado ao gateway, limites de chamada no processo e verificação independente de evidência via validador confiável do host. Integração externa real, imposição de timeout e validação CI ainda pendentes.

- **V12.10 — Reconciliação conservadora (em validação):** RecoveryCoordinator consulta estado externo de operações pendentes; só fecha como aplicada com evidência validada; fecha não aplicada sem autorizar retry; mantém desconhecida ou inconclusiva pendente. Sem retry ou rollback automático.
\n- **V12.11 inicial (em validação):** quota cumulativa persistente com reservas transacionais, testes de restart/concorrência/abrupt exit; crash points completos e lease de reconciliação permanecem pendentes.\n
- **V12.11.2 (em validação):** leases exclusivos de reconciliação com expiração e fencing tokens; validação do claim dentro da transação de append; teste multi-processo de quota. Não confundir implementação com CI aprovada.

- **V12.11.3 (em validação):** invariantes transacionais para transições de estado do ledger, com testes de início duplicado, execução sem início e conflito entre verificado/não executado.

- **V12.11.4 (em validação):** testes de falha ao persistir início de execução e encerramento abrupto de subprocesso durante adaptador; recuperação mantém operação pendente e bloqueia repetição com a mesma chave.
