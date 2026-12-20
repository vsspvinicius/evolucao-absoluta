## [12.4.1] — Portable Edition

- Added cross-platform command-line launcher: ea.py, Windows ea.bat and POSIX ea.sh.
- Added unified commands for version, prompt export, unit tests, repository checks and deterministic mission orchestration.
- Added a standard-library ZIP builder with exclusions for common secrets, private evaluation packages and local evidence.
- Expanded installation guide for Windows, macOS, Linux, prompt-only setup, local model endpoints, updates and safety.
- Added distribution tests and a CI artifact build after repository checks.
- This is packaging and usability work; it does not change the default V11 prompt or establish behavioral superiority.
- License remains undecided; no open-source or commercial redistribution grant is claimed.

## [12.4.0] — Adjudicação independente e cega

- Adicionado fluxo para gerar template apenas com dimensões e falhas críticas discordantes entre dois avaliadores.
- Terceiro revisor precisa ter identidade distinta, justificar cada decisão e resolver todas as divergências antes da emissão do relatório.
- Preserva notas e justificativas originais A/B, decisões finais e justificativas de adjudicação sem sobrescrever arquivos.
- Divergências sobre falhas críticas exigem decisão explícita true/false; não há média automática nem voto por maioria.
- Relatório permanece cego e não promove prompts; a avaliação real e a validade das decisões humanas continuam pendentes.

## [12.3.0] — Concordância entre avaliadores

- Adicionado comparador cego de duas avaliações independentes, sem exigir a chave de identidade das versões.
- Calcula concordância exata, kappa ponderado linear/quadrático por dimensão, diferença absoluta média, matrizes de confusão e concordância/kappa para falhas críticas.
- Lista divergências por identificador cego para adjudicação humana, preservando avaliações originais.
- Recusa avaliadores com IDs iguais, cobertura incompleta, duplicações, pontuações inválidas e divergências de cenário.
- Kappa indefinido permanece null; o relatório explicita limites de prevalência e validade.
- O relatório não determina qual avaliação está correta e não promove prompts.

## [12.2.0] — Avaliação independente e cega

- Adicionado gerador de pacotes de avaliação cegos com identificadores aleatórios, ordem embaralhada e remoção de metadados de versão, prompt, commit e arquivos de origem.
- A chave privada de identidade é gerada separadamente e vinculada ao hash SHA-256 do pacote; não é criptografada e deve permanecer sob acesso restrito.
- Adicionado processo de abertura de identidade após congelamento das pontuações, com cobertura integral, notas válidas e justificativas obrigatórias por dimensão.
- Incluída rubrica de oito dimensões e protocolo de falha crítica, além de testes para integridade, isolamento de evidências e comparabilidade de ambiente.
- A cegueira é operacional, não perfeita: o conteúdo da resposta pode revelar pistas sobre a versão.
- Avaliação humana, concordância entre avaliadores e execução comportamental real permanecem pendentes.

## [12.1.0] — Laboratório de Inteligência Comportamental

- Executor comportamental agora registra explicitamente a versão do prompt e impede retomada de checkpoint com versão divergente.
- Comparador rejeita baterias com condições de execução incompatíveis nos campos registrados.
- Adicionada matriz de comparação pareada V11.0 × V11.1 × V12.0 e gate de elegibilidade para revisão humana, sem promoção automática.
- Adicionados testes unitários e documentação de execução e interpretação.
- Validação comportamental real, pontuação independente e concordância entre avaliadores continuam pendentes.

## V12.1 — laboratório de inteligência comportamental (2026-12-20)

- Parameterized `scripts/run_behavioral_tests.py` with `--prompt-version`; prompt identity is included in evidence and checkpoint configuration to prevent cross-version resume.
- Hardened `scripts/compare_behavioral_versions.py` to reject comparisons with different platform, model, model version, endpoint, temperature or scenario-catalog hash. Prompt hash remains the intentional independent variable.
- Added `scripts/compare_behavioral_matrix.py` for pairwise comparison of V11.1 vs V11.0, V12.0 vs V11.0 and V12.0 vs V11.1, with a human-review eligibility gate and no automatic promotion.
- Added unit tests and `docs/V12_1_BEHAVIORAL_LAB.md`; updated runner guide and README.
- Live model execution, human scoring, evaluator agreement and behavioral validation remain pending.

## V12.0 — prompt mestre consolidado candidato (2026-12-20)

- Created `prompts/EVOLUCAO_ABSOLUTA_V12_MESTRE_CONSOLIDADO_CANDIDATO.md`, a unified synthesis of the V1.1–V11.1 review lineage and recovered V11.0 baseline.
- Created `docs/V12_TRACEABILITY_MATRIX.md` mapping each source version and capability to the consolidated prompt, including preserved, merged, specialized and explicitly non-promised capabilities.
- V12.0 is a candidate, not the default prompt. V11.0 remains unchanged pending controlled behavioral comparison, regression review and explicit promotion.
- No claim of autonomous runtime, persistent memory, continuous monitoring, model retraining or universal platform compatibility is made.
- Behavioral comparison V11.0 vs V11.1 vs V12.0 remains pending.

## Prompt review — V11.1 revisada: autoverificação e autocorreção reproduzíveis (2026-12-20)

- Added `prompts/EVOLUCAO_ABSOLUTA_V11_1_REVISADA.md`, an improved revision of the recovered V11.0 master prompt.
- Strengthens requirement-to-evidence contracts, multidimensional verification, adversarial review, bounded self-correction, evidence provenance, reproducible behavioral testing, severity-aware evaluation, baseline comparison, uncertainty calibration and platform-specific portability.
- Defines 30 minimum behavioral scenarios and explicit promotion criteria; the V11.0 default remains unchanged until comparative behavioral testing and approval.
- CI and repository validation do not establish agent behavioral validity. Comparative model-based tests remain pending.

## Prompt review — V10.1 revisada: arquitetura evolutiva integrada (2026-12-20)

- Added a reconstructed and improved integrated-architecture prompt based on the historical V10.0 concept; the original full text remains unrecovered.
- Defines mission contracts, a logical coordination core, capability catalog, module interfaces, minimal composition, dependency planning, conflict resolution, explicit operational states, shared-context governance, security, verification, observability, recovery, compatibility and coordinated evolution.
- Maps existing V11.2–V12.0 engines and tools to their documented limits; explicitly avoids claiming a general autonomous runtime or unimplemented integrations.
- Adds 25 behavioral test scenarios covering contracts, dependencies, authorization, security, failure recovery, integration, global outcomes and false capability claims.
- V11 default prompt remains unchanged; behavioral comparison and operational validation are pending.

## Prompt review — V9.1 revisada: inteligência sistêmica e otimização global (2026-12-20)

- Added a reconstructed and improved systemic-intelligence prompt based on the historical V9.0 concept.
- Defines system boundaries, component/dependency mapping, global objectives, operational diagnosis, root-cause hypotheses, observed versus structural bottlenecks, indirect effects, feedback loops, local/global optimization, trade-offs, scenarios, resilience and sustainability.
- Adds intervention prioritization, controlled experimentation, human-impact governance, outcome measurement and contextual learning.
- Explicitly distinguishes structural graph centrality from measured operational bottlenecks, hypotheses from causal proof, scenarios from forecasts, and recommendations from implemented changes.
- Historical V9.0 full prompt remains unrecovered; this artifact is a reconstruction, not a literal original.
- V11 default prompt remains unchanged; behavioral comparison and validation are pending.

## Prompt review — V8.1 revisada: inteligência adaptativa (2026-12-20)

- Added a reconstructed and improved adaptive-intelligence prompt based on the historical V8.0 concept.
- Defines adaptive mission diagnosis, work modes, proportional depth, dynamic module/tool selection, incremental planning, adaptation triggers, controlled replanning, stability safeguards, resource-aware execution and uncertainty handling.
- Reinforces invariant governance, explicit authorization, safe recovery, stopping criteria and the decision not to adapt.
- Adds contextual learning, controlled calibration, meta-adaptation and 20 behavioral test scenarios.
- Historical V8.0 full prompt remains unrecovered; this artifact is a reconstruction, not a literal original.
- V11 default prompt remains unchanged; behavioral comparison and validation are pending.

## Prompt review — V7.1 revisada: orquestração inteligente de ferramentas (2026-12-20)

- Added a reconstructed and improved tool-orchestration prompt based on the historical V7.0 concept.
- Defines mission diagnosis, proportional tool selection, capability contracts, dependency planning, preflight checks, authorization boundaries, untrusted-content handling, budgets, idempotency, state management, failure recovery, result verification, multi-system coordination, observability and resumability.
- Adds safeguards for unknown outcomes, non-idempotent retries, partial effects, compensation and irreversible operations.
- Maps the method to existing V11.8.0 execution planning, V11.9.0 recovery monitoring and V12.0.0 orchestration engines while explicitly preserving their implementation limits.
- Adds 20 behavioral test scenarios and acceptance dimensions.
- Historical V7.0 full prompt remains unrecovered; this artifact is a reconstruction, not a literal original.
- V11 default prompt remains unchanged; behavioral comparison and validation are pending.

## Prompt review — V6.1 revisada: memória e aprendizagem contínua (2026-12-20)

- Added a reconstructed and improved memory and continuous-learning prompt based on the historical V6.0 concept.
- Defines four memory layers: task context, project, engineering, and long-term memory.
- Adds lifecycle governance for capture, classification, provenance, temporal validity, deduplication, conflict resolution, consolidation, selective retrieval, retention, privacy, correction, and supersession.
- Separates declarations, observations, external sources, inferences, hypotheses, tested outcomes, confirmed outcomes, disputed records, and invalidated information.
- Adds evidence-based learning, cautious generalization, memory-quality metrics, acceptance tests, and meta-learning for the memory architecture.
- Clarifies that written policies do not create persistent storage or deletion capabilities; actual operations depend on available and authorized mechanisms.
- Historical V6.0 full prompt remains unrecovered; this artifact is a reconstruction, not a literal original.
- V11 default prompt remains unchanged; behavioral comparison and validation are pending.

## [12.0.0] - 2026-12-19
- Adicionado núcleo central de orquestração orientado a missão.
- Integra pipeline de diagnóstico/decisão/resultados, planejador de execução e monitor de estados.
- Introduz relatório unificado com etapas, bloqueios e fronteira explícita de autorização.
- Adicionados seis testes unitários, contrato de missão de exemplo e documentação.
- Não executa tarefas externas, não concede autorizações e não autentica evidências.
- O núcleo coordena motores determinísticos; não constitui runtime autônomo geral.

## [11.9.0] - 2026-12-19
- Adicionado monitor de estados de tarefas e análise de dependentes transitivos.
- Identifica tarefas bloqueadas/falhas, pré-requisitos pendentes e motivos ausentes.
- Recomenda alternativas de recuperação sem executá-las; aprovação humana obrigatória.
- Adicionados oito testes unitários e documentação.
- Atualizada versão esperada no validador estático.
- Não há telemetria em tempo real, retry, rollback ou autenticação de evidências.

## [11.8.0] - 2026-12-19
- Adicionado planejador de execução controlada com ordenação topológica de tarefas.
- Criada máquina de estados para autorização, início, conclusão, bloqueio e falha.
- Dependências devem estar concluídas antes de iniciar tarefas dependentes.
- Conclusão exige referência de evidência.
- Adicionados oito testes unitários, plano de exemplo e documentação.
- Corrigida versão esperada pelo validador estático para V11.8.0.
- O motor não executa tarefas externas e não autentica autorizações ou evidências.

## [11.7.0] - 2026-12-19
- Adicionado pipeline integrado para diagnóstico, decisão e análise de resultados.
- Incluída validação de bloqueios entre etapas e referências cruzadas de propostas.
- Alertas para resultados vinculados a propostas ausentes ou não selecionadas no portfólio atual.
- Adicionados cinco testes unitários e documentação de uso.
- O pipeline não executa propostas, não altera pesos e não comprova causalidade.

## [11.6.0] - 2026-12-19
- Adicionado motor determinístico de registro e comparação de resultados previstos e observados.
- Incluídos baseline, métrica, unidade, janela, fonte, nível de evidência, confiança, efeitos colaterais e custo de oportunidade.
- Estados planejado, observado, confirmado, contestado e invalidado, com regras explícitas.
- Desvios são calculados sem inferir causalidade ou sucesso global.
- Nenhum peso do motor de decisão é alterado automaticamente.
- Adicionados dez testes unitários, exemplo JSON e documentação.
- Medições reais e validação comportamental do agente permanecem pendentes.

## [11.5.1] - 2026-12-19
- Adicionado auditor cruzado da matriz de rastreabilidade contra inventário, catálogo comportamental e arquivos reais.
- Separadas e verificadas referências a cenários Bxx e arquivos de testes unitários.
- Bloqueados estados de evidência inválidos e referências quebradas; mantida validação comportamental global pendente.
- Adicionados cinco testes unitários e documentação.
- Corrigida a validação estática para reconhecer a versão 11.5.1 e executar a auditoria cruzada.
- A auditoria confirma consistência referencial, não comprova implementação semântica nem comportamento real do agente.

# Changelog

## [11.5.0] - 2026-12-19
- Adicionada matriz estruturada de rastreabilidade V1–V11 para as 12 capacidades atuais.
- Documentados requisitos, artefatos, testes, critérios de aceitação, lacunas e confiança do mapeamento.
- Registradas limitações de recuperação histórica, inclusive a ausência do prompt original integral V10.
- Atualizados README, roadmap, manifesto e validador.
- A matriz é rastreabilidade documental inicial; não comprova equivalência integral nem valida comportamento do agente.


## [11.4.1] - 2026-12-19
- Adicionada auditoria evolutiva documental de V1 a V11.4.0, com contribuições, lacunas, riscos e limitações.
- Adicionado roadmap priorizado que orienta consolidação, validação operacional e aprendizagem por resultados antes de expansão adicional.
- Atualizados README, manifesto e validador para incluir os novos documentos.
- Esta versão é uma consolidação documental; não adiciona runtime nem valida comportamento real do agente.


## [11.4.0] - 2026-12-19
- Adicionado sistema de diagnóstico de oportunidades com observações rastreáveis, classificação de evidências e confiança conservadora.
- Separados problema observado, hipótese de causa e mudança proposta.
- Adicionada análise de alavancagem estrutural por dependentes transitivos no grafo de capacidades, explicitamente distinta de gargalo operacional medido.
- Adicionada geração de propostas compatíveis com o motor V11.3.0.
- Incluídos limites de entrada, validação de referências, fontes e classificações.
- Adicionados doze testes unitários e documentação.
- O sistema não descobre fatos autonomamente, não comprova causas e não executa mudanças.

## [11.3.0] - 2026-12-19
- Adicionado motor determinístico para pontuar propostas de melhoria por impacto, urgência, confiança, alavancagem, alinhamento estratégico, esforço e risco.
- Adicionada seleção de portfólio dentro de orçamento, respeitando dependências entre propostas.
- Propostas bloqueadas ou que exigem autorização são excluídas automaticamente.
- Incluídos limites de entrada, validação de dados e alertas de incerteza.
- Adicionados dez testes unitários e documentação.
- Pontuações permanecem julgamentos fornecidos pelo operador; o motor não estima ROI nem executa propostas.
- O resultado é uma recomendação para decisão humana, não autorização de execução.

## [11.2.0] - 2026-12-18
- Adicionado inventário arquitetural com 12 capacidades, IDs estáveis, responsabilidades, criticidade, dependências e casos de teste associados.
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

## [11.1.0] - 2026-12-18
- Adicionado criador/verificador de âncoras de integridade para ledgers de evidências.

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

## Prompt review — 2026-12-19

- Added V1.1 reconstructed and improved founding prompt; original V1 full text remains unrecovered.
- Added V2.1 reconstructed and improved proactive autonomy prompt; original V2 full text remains unrecovered.
- Added/updated `docs/PROMPT_REVIEW_PROGRAM.md` with provenance, review method, maturity states, and pending behavioral validation.
- These prompt revisions do not change the default V11 prompt or claim behavioral superiority; testing and integration remain pending.


## Prompt review — V3.1 revisada (2026-12-20)

- Added reconstructed and improved recursive-intelligence prompt based on the historical V3.0 concept.
- Explicitly separates recursive review of the object, method, and strategy; adds iteration value tests, stopping criteria, critical perspectives, and safeguards against unproductive loops.
- Clarifies that this review-trail label is V3.1 while the historical source concept is V3.0; historical V3.1 metaevolution remains a separate upcoming review.
- Original historical V3.0 full prompt remains unrecovered; the new artifact is a reconstruction, not a literal original.
- V11 default prompt remains unchanged; behavioral comparison and validation are pending.


## Prompt review — V3.2 revisada: Metaevolução (2026-12-20)

- Added reconstructed and improved metaevolution prompt based on the historical V3.1 concept.
- Defines three evolution targets: the work object, the development method, and the architecture of the evolution process.
- Adds contribution classification, a controlled metaevolution pipeline, generalization checks, conflict and regression audits, evidence states, memory governance, complexity control, prioritization, and acceptance criteria.
- Explicitly distinguishes proposed, specified, implemented, tested, confirmed, and consolidated learning states.
- Historical V3.1 full prompt remains unrecovered; the new artifact is a reconstruction, not a literal original.
- V11 default prompt remains unchanged; behavioral comparison and validation are pending.


## Prompt review — V4.1 revisada: arquitetura modular, orquestração e governança (2026-12-20)

- Added reconstructed and improved modular-architecture prompt based on the historical V4.0 concept.
- Defines layered architecture, module contracts, capability selection, orchestration flow, dependency/conflict management, failure isolation and recovery.
- Strengthens cross-cutting governance, engineering memory, traceability, regression prevention, versioning, architectural validation and meta-engineering.
- Separates documentary consistency, structural integrity, technical integration, behavioral validation and operational effectiveness.
- Historical V4.0 full prompt remains unrecovered; this artifact is a reconstruction, not a literal original.
- V11 default prompt remains unchanged; behavioral comparison and validation are pending.


## Prompt review — V5.1 revisada: inteligência experimental (2026-12-20)

- Added reconstructed and improved experimental-intelligence prompt based on the historical V5.0 concept.
- Defines testable hypotheses, preregistered criteria, baselines, comparators, primary and guardrail metrics, controlled execution, uncertainty analysis, confounders, counterevidence, replication and robustness.
- Adds explicit decisions to adopt, conditionally adopt, retest, adapt, reject, defer or not experiment.
- Includes meta-experimentation and safeguards against metric gaming, cherry-picking, overfitting and false causal claims.
- Historical V5.0 full prompt remains unrecovered; this artifact is a reconstruction, not a literal original.
- V11 default prompt remains unchanged; behavioral comparison and validation are pending.
