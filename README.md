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
- Consulte `tests/BEHAVIORAL_TEST_CASES.json` para o catálogo estruturado de casos.
- Copie `tests/BEHAVIORAL_RESULTS_TEMPLATE.json`, preencha ambiente, commit, notas, oito pontuações (0–2), falha crítica e referência de evidência.
- Execute `python scripts/evaluate_behavioral_results.py caminho/para/resultados.json` para calcular o resultado. Código 0 = bateria completa aprovada; 1 = reprovação; 2 = dados incompletos ou uso incorreto.
- O avaliador verifica os registros inseridos; não chama um modelo, não gera respostas e não autentica a veracidade das evidências. As respostas devem ser coletadas no modelo/plataforma que está sendo testado.

## Executor comportamental
Consulte [guia de execução](docs/BEHAVIORAL_RUNNER.md), [execução incremental e retomável](docs/INCREMENTAL_BEHAVIORAL_EXECUTION.md) e [validação com recursos limitados](docs/RESOURCE_AWARE_VALIDATION.md). O executor aceita APIs compatíveis com OpenAI Chat Completions, usa Ollama local como padrão e grava respostas brutas e resultados localmente. Ele não avalia nem valida o agente.

É possível selecionar um cenário por chamada com `--case B01`. A partir da V11.0.7, o executor oferece checkpoint local e retomada com verificação de configuração e evidências. Não há sincronização entre computadores nem suporte a duas instâncias simultâneas no mesmo checkpoint.

## Auditoria das evidências
Antes da avaliação humana, execute `python scripts/audit_behavioral_evidence.py behavioral-results.json`. O auditor verifica completude, referências seguras, metadados e SHA-256; não prova autoria nem veracidade. Consulte [Auditoria de evidências](docs/EVIDENCE_AUDIT.md). Registros antigos sem digest devem ser preservados como histórico; não altere os arquivos manualmente para contornar a auditoria.

## Livro-razão de evidências
Após uma auditoria estrutural sem erros, é possível criar e verificar um ledger encadeado por SHA-256:

```bash
python scripts/evidence_ledger.py create behavioral-results.json --evidence-dir behavioral-evidence --output behavioral-ledger.json
python scripts/evidence_ledger.py verify behavioral-ledger.json behavioral-results.json --evidence-dir behavioral-evidence
```

O ledger não sobrescreve arquivos existentes. Para entender a cadeia, as limitações e a necessidade de ancoragem externa do `head_hash`, consulte [Livro-razão de evidências](docs/EVIDENCE_LEDGER.md).

## Âncoras de integridade — V11.1.0
A âncora registra SHA-256 do arquivo ledger, `head_hash`, `event_count`, timestamp UTC e commit opcional declarado pelo operador. Ela detecta divergências contra uma referência preservada, mas não é assinatura digital.

```powershell
python scripts/anchor_evidence_ledger.py create behavioral-ledger.json --output behavioral-ledger.anchor.json
python scripts/anchor_evidence_ledger.py verify behavioral-ledger.anchor.json
```

A criação recusa sobrescrever uma âncora existente. Preserve o arquivo da âncora fora do mesmo ambiente do ledger para obter uma referência independente. Consulte [Âncoras de integridade](docs/EVIDENCE_ANCHORS.md).

## Verificação do repositório
Com Python 3 instalado, execute:
```bash
python -m unittest discover -s tests -p "test_*.py" -v
python scripts/validate_repo.py
```
O GitHub Actions também executa verificações estáticas em pushes para `main` e pull requests. Um resultado aprovado confirma apenas os testes implementados, não a validação comportamental ou operacional do agente.

## Estado de maturidade
Este repositório contém arquitetura, prompts e documentação, além de verificações estáticas e uma bateria de testes comportamentais projetada. A bateria comportamental ainda precisa ser executada e registrada no ambiente-alvo. O repositório não representa, por si só, um runtime autônomo, memória persistente externa, automação 24/7 ou software validado em produção.

## Integridade
- Não afirmar que uma ação foi executada sem confirmação observável.
- Distinguir proposta, análise, teste, validação e monitoramento.
- Não contornar permissões, políticas, segurança ou privacidade.
- Preservar capacidades existentes ao evoluir.
- Não adicionar módulos sem benefício justificável.

## Versionamento
Consulte [CHANGELOG](CHANGELOG.md) e [Histórico de versões](docs/VERSION_HISTORY.md).

## Licença
Nenhuma licença de uso foi atribuída ainda. Até que uma licença seja escolhida, não presuma concessão de direitos além dos aplicáveis por lei.
