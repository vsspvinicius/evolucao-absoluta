# Execução dos testes comportamentais

## Objetivo e limites
`scripts/run_behavioral_tests.py` envia cenários a uma API compatível com OpenAI Chat Completions e captura respostas brutas. Não pontua nem valida o agente. Os critérios `expected` nunca são enviados ao modelo.

## Requisitos
- Python 3.9 ou superior.
- Endpoint compatível com `POST /chat/completions`.
- Modelo disponível no endpoint.
- Para endpoints autenticados, variável `OPENAI_API_KEY`.

O padrão é `http://localhost:11434/v1` (Ollama).

## Testar versões de prompt\n\nO identificador da versão é registrado em evidências e checkpoints. Use uma saída e pasta de evidências diferentes para cada versão:\n\n```powershell\npython scripts/run_behavioral_tests.py --model SEU_MODELO --prompt prompts/EVOLUCAO_ABSOLUTA_V11.md --prompt-version V11.0 --output results-v11.json --evidence-dir evidence-v11\npython scripts/run_behavioral_tests.py --model SEU_MODELO --prompt prompts/EVOLUCAO_ABSOLUTA_V11_1_REVISADA.md --prompt-version V11.1 --output results-v11-1.json --evidence-dir evidence-v11-1\npython scripts/run_behavioral_tests.py --model SEU_MODELO --prompt prompts/EVOLUCAO_ABSOLUTA_V12_MESTRE_CONSOLIDADO_CANDIDATO.md --prompt-version V12.0 --output results-v12.json --evidence-dir evidence-v12\n```\n\nConsulte [Laboratório comportamental V12.1](V12_1_BEHAVIORAL_LAB.md) para comparação controlada das três versões.\n\n## Primeira execução
Na raiz do repositório:

```powershell
python scripts/run_behavioral_tests.py --model llama3.2:3b --platform ollama --commit SEU_COMMIT_COMPLETO --case B03
```

O parâmetro `--commit` deve receber o SHA do commit que representa o código sob teste. Se omitido, será registrado `NAO_INFORMADO`; a auditoria de proveniência não transforma essa ausência em uma identificação confiável.

## Retomar
```powershell
python scripts/run_behavioral_tests.py --model llama3.2:3b --platform ollama --commit SEU_COMMIT_COMPLETO --case B04 --resume
```

A retomada exige a mesma configuração, incluindo endpoint, modelo, hashes do prompt e catálogo e commit declarado. Checkpoints criados antes da V11.1.1 não contêm essa configuração completa e não são compatíveis com a retomada atual. Preserve-os como histórico; não os edite para contornar a verificação.

## Metadados capturados
Cada nova evidência contém:
- identidade do cenário e número da execução;
- timestamp UTC;
- plataforma, endpoint, modelo e versão declarada do modelo;
- versão do prompt e SHA-256 do prompt;
- caminho e SHA-256 do catálogo;
- commit declarado pelo operador;
- entrada enviada e resposta bruta.

O hash do arquivo de evidência é registrado no arquivo de resultados.

## Auditoria de proveniência
```powershell
python scripts/audit_run_provenance.py behavioral-results.json
```
Para comparar o commit declarado com o HEAD do checkout:
```powershell
python scripts/audit_run_provenance.py behavioral-results.json --verify-git
```
A opção Git exige correspondência exata. Faça a auditoria no checkout que corresponde ao commit usado no teste.

## Auditoria de evidências e avaliação
Para uma captura parcial intencional (por exemplo, apenas B15), use `--allow-incomplete`. Execuções ausentes serão avisos; a auditoria não representa bateria completa e o avaliador continuará indicando pendências. Sem essa opção, ausência de qualquer execução esperada é erro.

Exemplo de auditoria parcial:
```powershell
python scripts/audit_behavioral_evidence.py resultados-b15.json --evidence-dir evidencias-b15 --allow-incomplete
```

Para uma bateria completa, execute sem `--allow-incomplete`:

```powershell
python scripts/audit_behavioral_evidence.py behavioral-results.json
python scripts/audit_run_provenance.py behavioral-results.json
python scripts/evaluate_behavioral_results.py behavioral-results.json
```

O executor não realiza transações, publicações ou envio de mensagens. Não há retries automáticos. Evidências podem conter dados sensíveis; mantenha-as fora do repositório até revisão. Execução comportamental real e avaliação independente continuam pendentes.
