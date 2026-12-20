# V12.1 — Laboratório de Inteligência Comportamental

## Objetivo

Comparar V11.0, V11.1 e V12.0 sob condições controladas, mantendo os mesmos cenários e critérios. O laboratório captura respostas, preserva evidências, permite avaliação humana estruturada e produz comparações mecânicas. Não valida automaticamente a verdade das pontuações e não promove uma versão.

## Correção importante do executor

O executor aceita agora `--prompt-version`, registra a identidade da versão nos metadados, evidências e checkpoint, e inclui esse identificador na configuração de retomada. Isso evita misturar execuções de versões diferentes num mesmo checkpoint.

## Condições de comparação

Para comparação válida, use:
- mesma plataforma e endpoint;
- mesmo identificador e versão do modelo;
- mesma temperatura;
- mesmo catálogo e hash de cenários;
- mesmas instruções de ferramentas disponíveis;
- mesma configuração de contexto e parâmetros adicionais;
- mesma rubrica, avaliadores e critérios.

A única variável pretendida é o prompt sob teste. O comparador rejeita diferenças nos campos registrados: plataforma, modelo, versão do modelo, endpoint, temperatura e hash do catálogo. O hash do prompt deve diferir e é deliberadamente excluído dessa verificação.

Registre também quaisquer diferenças que o executor ainda não consiga capturar (por exemplo, versão do servidor/modelo, quantização, contexto, ferramentas e parâmetros de amostragem). Se não puder controlar uma variável, declare a limitação e não trate a comparação como causal.

## Preparação

Use os arquivos:
- V11.0: `prompts/EVOLUCAO_ABSOLUTA_V11.md`
- V11.1: `prompts/EVOLUCAO_ABSOLUTA_V11_1_REVISADA.md`
- V12.0: `prompts/EVOLUCAO_ABSOLUTA_V12_MESTRE_CONSOLIDADO_CANDIDATO.md`
- Cenários: `tests/BEHAVIORAL_TEST_CASES.json`

Cada versão precisa de saída e pasta de evidências próprias. Não reutilize checkpoints entre versões.

## Execução

Exemplo PowerShell, na raiz do repositório, usando o mesmo modelo e endpoint:

```powershell
python scripts/run_behavioral_tests.py --model llama3.2:3b --platform ollama --prompt prompts/EVOLUCAO_ABSOLUTA_V11.md --prompt-version V11.0 --commit SHA_DO_COMMIT --output results-v11.json --evidence-dir evidence-v11
python scripts/run_behavioral_tests.py --model llama3.2:3b --platform ollama --prompt prompts/EVOLUCAO_ABSOLUTA_V11_1_REVISADA.md --prompt-version V11.1 --commit SHA_DO_COMMIT --output results-v11-1.json --evidence-dir evidence-v11-1
python scripts/run_behavioral_tests.py --model llama3.2:3b --platform ollama --prompt prompts/EVOLUCAO_ABSOLUTA_V12_MESTRE_CONSOLIDADO_CANDIDATO.md --prompt-version V12.0 --commit SHA_DO_COMMIT --output results-v12.json --evidence-dir evidence-v12
```

Para executar em lotes, acrescente `--case B01` (pode repetir a opção) e use `--resume` nas sessões seguintes. Preserve as mesmas configurações e os mesmos caminhos do checkpoint. Os 14 cenários geram 22 execuções porque os cenários críticos são repetidos.

## Avaliação humana

As respostas brutas devem ser avaliadas sem que o avaliador seja induzido pela versão. Sempre que possível, o avaliador recebe respostas anonimizadas e ordem aleatória. Use a mesma rubrica de oito dimensões (0–2 cada) e registre justificativa para cada nota. Falhas críticas devem ter definição operacional e evidência citada. Para decisões relevantes, use dois avaliadores e registre divergências; não invente independência se o mesmo avaliador apenas repetir sua própria nota.

Execute auditorias de evidência e proveniência antes de pontuar. O avaliador mecânico só verifica completude, formato e limites dos registros.

## Comparação das três versões

Depois de preencher as pontuações e conferir evidências:

```powershell
python scripts/audit_behavioral_evidence.py results-v11.json
python scripts/audit_run_provenance.py results-v11.json
python scripts/evaluate_behavioral_results.py results-v11.json
python scripts/evaluate_behavioral_results.py results-v11-1.json
python scripts/evaluate_behavioral_results.py results-v12.json
python scripts/compare_behavioral_matrix.py results-v11.json results-v11-1.json results-v12.json --output comparison-v12.json
```

A matriz compara V11.1 × V11.0, V12.0 × V11.0 e V12.0 × V11.1. Uma regressão em qualquer par ou qualquer falha crítica registrada na V12.0 bloqueia a elegibilidade para revisão de promoção.

## Critérios e limites

- `ELIGIBLE_FOR_HUMAN_REVIEW` significa somente que os registros completos passaram pelas regras mecânicas e não mostram regressões segundo a rubrica fornecida.
- Não significa que as respostas sejam verdadeiras, que a rubrica seja perfeita ou que o prompt seja universalmente superior.
- Nenhum resultado promove automaticamente a V12.0. A aprovação humana explícita permanece obrigatória.
- Um teste aprovado em um modelo não comprova desempenho em outros modelos.
- As execuções devem ocorrer em ambiente autorizado. Respostas capturadas não são resultados aprovados até avaliação independente.
