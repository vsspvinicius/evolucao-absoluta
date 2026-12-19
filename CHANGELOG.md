# Changelog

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
- Adicionado auditor somente leitura para integridade, completude e consistência de evidências.
- Incluídos controles de SHA-256, metadados, referências confinadas ao diretório, ausências e duplicidades.
- Executor registra digest SHA-256 e referência relativa da evidência, verificando o digest durante retomadas.
- Adicionados testes unitários e documentação; validação comportamental real permanece pendente.

## [11.0.7] - 2026-12-18
- Adicionado checkpoint incremental ao executor comportamental.
- Implementada retomada com verificação de modelo, endpoint, hashes do prompt e catálogo.
- Evidências e checkpoint gravados atomicamente; registros existentes preservados.
- Validação comportamental real permanece pendente.

## [11.0.6] - 2026-12-18
- Documentada estratégia de desenvolvimento e validação em ambientes com recursos limitados.
- Separados desenvolvimento sem inferência, validação local mínima e endpoint remoto autorizado.

## [11.0.5] - 2026-12-18
- Adicionado executor comportamental compatível com API OpenAI, captura de evidências e testes unitários.
- Execução comportamental real e avaliação independente permanecem pendentes.

## [11.0.4] - 2026-12-18
- Adicionados testes unitários para avaliador e verificações do template de 22 execuções.
- GitHub Actions executa testes unitários e validação estática.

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
