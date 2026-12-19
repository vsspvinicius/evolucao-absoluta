# Changelog

## [11.1.0] - 2026-12-18
- Adicionado criador/verificador de âncoras de integridade para ledgers de evidências.
- Âncora registra SHA-256 do arquivo ledger, head_hash, event_count, timestamp UTC e commit opcional declarado.
- Criação exclusiva impede sobrescrita; verificação confere integridade, metadados e referência relativa confinada.
- Documentados modelos de confiança, preservação externa e limites de autenticidade; nenhuma assinatura digital é simulada.
- Adicionados testes unitários de integridade, divergência, traversal, timestamp e proteção contra sobrescrita.
- CI e validação comportamental do agente permanecem pendentes de confirmação.

## [11.0.9] - 2026-12-18
- Adicionado livro-razão de evidências com encadeamento SHA-256 por evento.
- Incluídos comandos separados para criação sem sobrescrita e verificação da cadeia.
- Ledger relaciona caso, execução, evidência, digest e metadados de contexto disponíveis.
- Documentada a necessidade de ancoragem externa do hash final para maior resistência a reescrita integral.
- Adicionados testes unitários; CI e validação comportamental permanecem pendentes de confirmação.

## [11.0.8] - 2026-12-18
- Adicionado auditor somente leitura para integridade, completude e consistência de evidências comportamentais.
- Incluídos controles de SHA-256, metadados, referências confinadas ao diretório, ausências e duplicidades.
- Executor passa a registrar digest SHA-256 e referência relativa da evidência, verificando o digest durante retomadas.
- Adicionados testes unitários e documentação; validação comportamental real permanece pendente.

## [11.0.7] - 2026-12-18
- Adicionado checkpoint incremental ao executor comportamental.
- Implementada retomada com verificação de modelo, endpoint, hash do prompt e hash do catálogo.
- Evidências e checkpoint gravados com substituição atômica.
- Registros e pontuações existentes preservados durante retomada.
- Evidências existentes sem registro podem ser recuperadas após verificação.
- Execução nova não sobrescreve resultados existentes.
- Adicionados testes unitários para integridade, hashes e evidências de retomada.
- Validação comportamental real permanece pendente.

## [11.0.6] - 2026-12-18
- Documentada estratégia de desenvolvimento e validação em ambientes com recursos limitados.
- Separados desenvolvimento sem inferência, validação local mínima e endpoint remoto autorizado.
- Explicitados os limites atuais de execução parcial: não há retomada automática nem mesclagem segura entre sessões.
- Mantida a validação comportamental real como pendente.

## [11.0.5] - 2026-12-18
- Added an OpenAI-compatible behavioral test runner with isolated conversations and raw response evidence capture.
- Kept expected criteria out of model inputs and scoring outside the runner.
- Added runner unit tests and execution documentation for Ollama and compatible endpoints.
- Evidence and result files are generated locally; no credentials or test outputs are committed automatically.
- Real-model behavioral execution and independent scoring remain pending.

## [11.0.4] - 2026-12-18
- Added unit tests for the behavioral-results evaluator.
- Fixed duplicate detection for incomplete records and restricted runs to the exact planned schedule.
- Strengthened template validation to require all 22 unique case/run combinations.
- GitHub Actions now runs unit tests before repository validation.
- Behavioral execution of the AI agent remains pending.

## V11.0.3 — Avaliação comportamental reproduzível
- Adicionado catálogo JSON estruturado dos 14 casos comportamentais.
- Adicionado template de resultados com oito dimensões de pontuação por caso.
- Adicionado avaliador local para calcular aprovação, reprovação e pendências a partir de evidências registradas.
- Ampliadas verificações estáticas para validar catálogo e template; o avaliador não executa nem valida o comportamento do modelo.

## V11.0.2 — Recuperação histórica e protocolo comportamental
- Criado registro de proveniência da V10, separando conteúdo recuperado de conteúdo não recuperado.
- Adicionada reconstrução técnica não literal da V10 em arquivo próprio, sem apresentá-la como original integral.
- Criado catálogo de 14 testes comportamentais com entradas e resultados esperados.
- Criado modelo de registro de execução e critérios objetivos de aprovação.
- Ampliado plano de testes para separar CI estático de validação comportamental.

## V11.0.1 — Correções documentais e verificação estática
- Corrigidas instruções de validação do repositório.
- Adicionado script Python para verificar estrutura, manifesto, seções-chave e referências.
- Adicionado workflow GitHub Actions para executar verificações em push e pull request.
- Registradas limitações dos testes estáticos e pendências comportamentais.
- Adicionada auditoria de qualidade e esclarecida a natureza resumida do documento V10.

## V11.0.0 — Inteligência autoverificável e autocorretiva
- Formalizado ciclo de produção, inspeção, correção e reinspeção.
- Introduzidos estados de evidência: especificada, analisada, testada, validada e monitorada.
- Reforçados testes adversariais, integridade de execução e critérios de parada.
- Integradas capacidades anteriores de modularidade, experimentação, memória, orquestração, adaptação e otimização sistêmica.

## V10.0.0 — Arquitetura evolutiva integrada
- Introduzido núcleo central de coordenação.
- Integradas inteligência, orquestração, conhecimento, governança e avaliação.
