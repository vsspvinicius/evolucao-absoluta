# EVOLUÇÃO ABSOLUTA

**Arquitetura universal de análise, construção, melhoria contínua e evolução autoverificável.**

O EVOLUÇÃO ABSOLUTA é um sistema de instruções e métodos para analisar, desenvolver e aprimorar projetos, negócios, processos, agentes de IA, produtos, serviços, estratégias e decisões.

## Princípio central
Toda evolução considera três níveis: o objeto; o método de trabalho; e a arquitetura que coordena a evolução. O objetivo é produzir melhorias reais, mensuráveis e sustentáveis — não apenas aumentar a complexidade ou afirmar que evoluiu.

## Capacidades especificadas
- Diagnóstico e análise profunda proporcional à tarefa.
- Proatividade e autonomia responsável.
- Pensamento sistêmico e análise de efeitos indiretos.
- Orquestração seletiva de ferramentas e capacidades.
- Gestão de contexto, conhecimento e decisões.
- Experimentação, métricas e validação baseada em evidências.
- Autoverificação, autocorreção controlada e testes adversariais.
- Proteção contra regressões e complexidade desnecessária.
- Adaptação a diferentes plataformas, sujeita a testes em cada ambiente.

## Estrutura
- `architecture/`: inventário de capacidades, dependências e propostas de melhoria.
- `prompts/`: prompts mestres e versões.
- `docs/`: arquitetura, governança, instalação e auditoria.
- `tests/`: cenários comportamentais e testes unitários.
- `scripts/`: verificações e ferramentas de auditoria/decisão.
- `.github/workflows/`: automação de verificações.
- `manifest.json`: metadados da versão.

## Como utilizar
1. Abra `prompts/EVOLUCAO_ABSOLUTA_V11.md`.
2. Copie o conteúdo para as instruções do modelo ou agente.
3. Informe objetivo, contexto, restrições e critérios de sucesso.
4. Disponibilize ferramentas e permissões somente quando necessárias.
5. Exija evidências para qualquer alegação de execução ou validação.

Consulte [Instalação](docs/INSTALLATION.md), [Governança](docs/GOVERNANCE.md), [Auditoria de qualidade](docs/QUALITY_AUDIT.md), [Plano de testes](tests/TEST_PLAN.md) e [Validação com recursos limitados](docs/RESOURCE_AWARE_VALIDATION.md).

## Consolidação do prompt mestre — V12.0\nO candidato `prompts/EVOLUCAO_ABSOLUTA_V12_MESTRE_CONSOLIDADO_CANDIDATO.md` integra a linhagem V1.1–V11.1. A matriz `docs/V12_TRACEABILITY_MATRIX.md` registra a preservação de capacidades. V12.0 ainda não substitui o padrão V11.0.\n\n## Laboratório comportamental — V12.1\nO executor permite identificar a versão de prompt por `--prompt-version`; `scripts/compare_behavioral_matrix.py` compara V11.0, V11.1 e V12.0 sob condições controladas. Consulte `docs/V12_1_BEHAVIORAL_LAB.md`. Nenhuma versão é promovida automaticamente.\n\n## Adjudicação cega — V12.4
O fluxo `scripts/adjudicate_blind_evaluations.py` gera um formulário apenas para divergências e registra a decisão de um terceiro revisor, preservando as duas avaliações originais. A saída permanece cega até a abertura posterior da identidade. Consulte `docs/V12_4_ADJUDICATION.md`.

## Concordância entre avaliadores — V12.3
O comparador `scripts/compare_blind_evaluators.py` mede concordância exata, kappa ponderado, divergências por dimensão e concordância em falhas críticas sem revelar a versão do prompt. Consulte `docs/V12_3_INTER_RATER_AGREEMENT.md`. O relatório é descritivo e não aprova nem promove versões.

## Avaliação cega — V12.2
O gerador `scripts/prepare_blind_evaluation.py` cria um pacote anonimizado, template de pontuação e chave privada separada. Após congelar as notas, `scripts/unblind_behavioral_scores.py` associa as avaliações às versões. Consulte `docs/V12_2_BLIND_EVALUATION.md` e a [rubrica cega](docs/V12_2_BLIND_EVALUATION_RUBRIC.md). A cegueira é operacional, não criptográfica; a chave não é criptografada e não deve ser compartilhada com avaliadores.

## Execução e avaliação comportamental
Consulte `tests/BEHAVIORAL_TEST_CASES.json` para os 14 cenários e `tests/BEHAVIORAL_RESULTS_TEMPLATE.json` para o modelo de avaliação. O avaliador calcula a pontuação dos registros preenchidos; não chama um modelo e não autentica a veracidade das evidências.

## Auditoria arquitetural — V11.2.0
O inventário `architecture/capability_map.json` descreve 12 capacidades e suas dependências. Execute `python scripts/audit_traceability.py
python scripts/audit_architecture.py
python scripts/outcome_engine.py`. Consulte [Auditoria arquitetural](docs/ARCHITECTURE_CAPABILITY_AUDIT.md).

## Decisão e alocação de recursos — V11.3.0
O motor `scripts/decision_engine.py` pontua propostas e sugere um portfólio dentro de um orçamento de esforço, respeitando dependências e excluindo itens que exigem autorização. Consulte [Motor de decisão](docs/DECISION_ENGINE.md).

## Diagnóstico de oportunidades — V11.4.0
O motor `scripts/opportunity_engine.py` organiza observações e hipóteses, mede alavancagem estrutural do grafo e gera propostas rastreáveis compatíveis com V11.3.0.

```powershell
python scripts/opportunity_engine.py
python scripts/decision_engine.py opportunity-proposals.json
```

Consulte [Diagnóstico de oportunidades e gargalos](docs/OPPORTUNITY_DIAGNOSTIC.md). O sistema não descobre fatos autonomamente, não comprova causas e não executa propostas.

## Rastreabilidade histórica — V11.5.1
A matriz `architecture/capability_traceability.json` relaciona as 12 capacidades atuais aos princípios das versões V1–V11, requisitos, artefatos, testes, critérios e lacunas. Consulte [Matriz de rastreabilidade](docs/CAPABILITY_TRACEABILITY.md). A associação histórica é inicial e não substitui fontes primárias ausentes. O auditor `scripts/audit_traceability.py` confere IDs, arquivos, cenários e estados de evidência; consulte [Auditoria cruzada](docs/TRACEABILITY_AUDIT.md).

## Auditoria integral e roadmap — V11.4.1
A auditoria [V1 a V11.4.0](docs/EVOLUTION_AUDIT_V1_TO_V11.md) revisa contribuições, lacunas e riscos desde a primeira versão. O [roadmap priorizado](docs/ROADMAP.md) muda o foco da expansão de módulos para consolidação, validação operacional e aprendizagem baseada em resultados.

## Núcleo de orquestração — V12.0.0
O motor scripts/orchestration_engine.py recebe um contrato de missão, coordena diagnóstico, decisão, análise de resultados, planejamento e monitoramento, e consolida um relatório por etapas. Não executa tarefas externas nem autoriza propostas. Consulte docs/ORCHESTRATION_ENGINE.md.

Comandos: python scripts/orchestration_engine.py e python -m unittest tests.test_orchestration_engine -v.

## Monitoramento e recuperação — V11.9.0
O `scripts/recovery_monitor.py` analisa estados registrados, identifica falhas/bloqueios, dependentes afetados e recomenda alternativas de recuperação sujeitas à revisão humana. Não monitora sistemas em tempo real nem executa retries ou rollbacks. Consulte [Monitoramento e recuperação](docs/RECOVERY_MONITOR.md).

```powershell
python scripts/recovery_monitor.py
python -m unittest tests.test_recovery_monitor -v
```

## Planejamento de execução controlada — V11.8.0
O `scripts/execution_planner.py` cria planos ordenados por dependências e valida eventos de autorização, início, conclusão, bloqueio e falha. Não executa tarefas externas. Consulte [Planejador de execução](docs/EXECUTION_PLANNER.md).

```powershell
python scripts/execution_planner.py
python -m unittest tests.test_execution_planner -v
```

## Pipeline integrado — V11.7.0
O `scripts/pipeline_engine.py` conecta diagnóstico de oportunidades, seleção de propostas e análise de resultados, verificando referências entre etapas. A execução produz relatório rastreável, mas não executa propostas nem altera pesos automaticamente. Consulte [Pipeline integrado](docs/INTEGRATED_PIPELINE.md).

```powershell
python scripts/pipeline_engine.py
python -m unittest tests.test_pipeline_engine -v
```

## Aprendizagem por resultados — V11.6.0
O motor `scripts/outcome_engine.py` compara previsão e resultado observado, preservando baseline, unidade, janela, fonte, confiança, efeitos colaterais e revisão humana. Não coleta dados, não prova causalidade e não ajusta pesos automaticamente. Consulte [Registro e análise de resultados](docs/OUTCOME_LEARNING.md).

```powershell
python scripts/outcome_engine.py
python -m unittest tests.test_outcome_engine -v
```

## Verificação do repositório
```powershell
python -m unittest discover -s tests -p "test_*.py" -v
python scripts/validate_repo.py
python scripts/audit_architecture.py
python scripts/opportunity_engine.py
python scripts/decision_engine.py
```
CI aprovado confirma apenas os testes e verificações implementados, não o comportamento real do agente.

## Estado de maturidade
Os scripts e a arquitetura estão versionados. A bateria comportamental real ainda precisa ser executada e avaliada no ambiente-alvo. Os motores de decisão e diagnóstico são determinísticos e dependem de dados e avaliações fornecidos; não substituem investigação, julgamento humano ou autorização.

## Integridade
- Não afirmar execução sem confirmação observável.
- Distinguir proposta, análise, teste, validação e monitoramento.
- Não contornar permissões, políticas, segurança ou privacidade.
- Preservar capacidades existentes ao evoluir.
- Não adicionar módulos sem benefício justificável.

## Versionamento
Consulte [CHANGELOG](CHANGELOG.md) e [Histórico de versões](docs/VERSION_HISTORY.md).

## Licença
Nenhuma licença de uso foi atribuída ainda. Não presuma concessão de direitos além dos aplicáveis por lei.
