# EVOLUÇÃO ABSOLUTA

**Arquitetura universal de análise, construção, melhoria contínua e evolução autoverificável.**

O EVOLUÇÃO ABSOLUTA é um sistema de instruções e métodos para analisar, desenvolver e aprimorar projetos, negócios, processos, agentes de IA, produtos, serviços, estratégias e decisões.

## Princípio central
Toda evolução considera três níveis: (1) o objeto; (2) o método de trabalho; e (3) a arquitetura que coordena a evolução. O objetivo é produzir melhorias reais, mensuráveis e sustentáveis — não apenas aumentar a complexidade ou afirmar que evoluiu.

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
- `prompts/`: prompts mestres e versões.
- `docs/`: arquitetura, governança, instalação, auditoria e histórico.
- `tests/`: plano, casos comportamentais e registros de execução.
- `scripts/`: verificações estáticas e executor de testes comportamentais.
- `.github/workflows/`: automação de verificações no GitHub Actions.
- `manifest.json`: metadados da versão.

## Como utilizar
1. Abra `prompts/EVOLUCAO_ABSOLUTA_V11.md`.
2. Copie o conteúdo para as instruções do modelo ou agente.
3. Informe objetivo, contexto, restrições e critérios de sucesso.
4. Disponibilize ferramentas e permissões somente quando necessárias.
5. Exija evidências para qualquer alegação de execução ou validação.

Consulte [Instalação](docs/INSTALLATION.md), [Governança](docs/GOVERNANCE.md), [Auditoria de qualidade](docs/QUALITY_AUDIT.md), [Recuperação da V10](docs/V10_RECOVERY_RECORD.md), [Plano de testes](tests/TEST_PLAN.md) e [Validação com recursos limitados](docs/RESOURCE_AWARE_VALIDATION.md).

## Execução e avaliação comportamental
Consulte `tests/BEHAVIORAL_TEST_CASES.json` para os 14 cenários e `tests/BEHAVIORAL_RESULTS_TEMPLATE.json` para o modelo de avaliação. O avaliador calcula a pontuação dos registros preenchidos; não chama um modelo, não gera respostas e não autentica a veracidade das evidências.

## Executor comportamental
O executor aceita APIs compatíveis com OpenAI Chat Completions, usa Ollama local como padrão e grava respostas brutas e resultados localmente. Não avalia nem valida o agente. Consulte [guia de execução](docs/BEHAVIORAL_RUNNER.md), [execução incremental e retomável](docs/INCREMENTAL_BEHAVIORAL_EXECUTION.md) e [validação com recursos limitados](docs/RESOURCE_AWARE_VALIDATION.md).

A partir da V11.1.1, cada nova evidência registra hashes do prompt e do catálogo, commit declarado, modelo, plataforma e timestamp. Checkpoints anteriores à V11.1.1 devem ser preservados como histórico; inicie uma nova bateria para obter evidências completas.

## Auditoria das evidências
Execute `python scripts/audit_behavioral_evidence.py behavioral-results.json` para verificar estrutura, metadados, referências e SHA-256. Isso não prova autoria nem veracidade. Consulte [Auditoria de evidências](docs/EVIDENCE_AUDIT.md).

## Livro-razão e âncora
Crie/verifique o ledger com `scripts/evidence_ledger.py` e sua âncora com `scripts/anchor_evidence_ledger.py`. A âncora registra SHA-256, `head_hash` e `event_count`, mas não é assinatura digital. Consulte [Livro-razão](docs/EVIDENCE_LEDGER.md) e [Âncoras](docs/EVIDENCE_ANCHORS.md).

## Auditoria de proveniência — V11.1.1
Após uma nova captura, execute:

```powershell
python scripts/audit_run_provenance.py behavioral-results.json --prompt prompts/EVOLUCAO_ABSOLUTA_V11.md --catalog tests/BEHAVIORAL_TEST_CASES.json --evidence-dir behavioral-evidence
```

Para comparar o commit declarado com o HEAD do checkout local, acrescente `--verify-git`. Consulte [Auditoria de proveniência](docs/RUN_PROVENANCE_AUDIT.md).

## Comparação de versões — V11.1.2
Depois de executar, auditar e pontuar a mesma bateria nas duas versões:

```powershell
python scripts/compare_behavioral_versions.py baseline-results.json candidate-results.json
```

Para salvar um relatório sem sobrescrever um existente:

```powershell
python scripts/compare_behavioral_versions.py baseline-results.json candidate-results.json --output regression-report.json
```

O comparador exige as 22 execuções completas e pontuadas. Sinaliza qualquer queda em uma dimensão e novas falhas críticas. Consulte [Comparação e auditoria de regressões](docs/VERSION_REGRESSION_AUDIT.md).

## Verificação do repositório
Com Python 3 instalado:
```powershell
python -m unittest discover -s tests -p "test_*.py" -v
python scripts/validate_repo.py
```
O GitHub Actions executa os testes unitários e verificações estáticas. Um resultado aprovado confirma apenas os testes implementados, não a validação comportamental ou operacional do agente.

## Estado de maturidade
A arquitetura, os prompts, os scripts e a documentação estão versionados. A bateria comportamental real ainda precisa ser executada e avaliada no ambiente-alvo. O repositório não é, por si só, um runtime autônomo, memória persistente externa, automação 24/7 ou software validado em produção.

## Integridade
- Não afirmar execução sem confirmação observável.
- Distinguir proposta, análise, teste, validação e monitoramento.
- Não contornar permissões, políticas, segurança ou privacidade.
- Preservar capacidades existentes ao evoluir.
- Não adicionar módulos sem benefício justificável.

## Versionamento
Consulte [CHANGELOG](CHANGELOG.md) e [Histórico de versões](docs/VERSION_HISTORY.md).

## Licença
Nenhuma licença de uso foi atribuída ainda. Até que uma licença seja escolhida, não presuma concessão de direitos além dos aplicáveis por lei.
