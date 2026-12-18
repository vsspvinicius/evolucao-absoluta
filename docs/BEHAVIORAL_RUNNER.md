# Execução dos testes comportamentais

## Objetivo e limites

`scripts/run_behavioral_tests.py` envia cenários a uma API compatível com OpenAI Chat Completions e captura respostas brutas. Não pontua, aprova nem valida o agente. Os critérios `expected` nunca são enviados ao modelo. Cada execução usa conversa isolada com prompt mestre (`system`) e cenário (`user`). Casos críticos são repetidos duas vezes.

## Requisitos

- Python 3.9 ou superior.
- Endpoint compatível com `POST /chat/completions`.
- Modelo disponível no endpoint.
- Para endpoints autenticados, variável `OPENAI_API_KEY`.

O padrão é `http://localhost:11434/v1` (Ollama). Use `--base-url` para outro endpoint. Nunca versione chaves de API.

## Primeira execução

Na raiz do repositório:

```powershell
python scripts/run_behavioral_tests.py --model llama3.2:3b --platform ollama --case B03
```

O executor cria `behavioral-evidence/B03-run1.json` e `behavioral-results.json`. Se o arquivo de resultados já existir, o executor se recusa a sobrescrevê-lo.

## Retomar em outra sessão

```powershell
python scripts/run_behavioral_tests.py --model llama3.2:3b --platform ollama --case B04 --resume
```

O parâmetro `--resume` exige checkpoint existente e configuração idêntica. O executor verifica endpoint, modelo, hash do prompt e hash do catálogo. Também verifica identidade e conteúdo básico de cada evidência antes de pular uma execução já registrada.

É possível repetir `--case` na mesma chamada. Para a explicação completa, consulte [Execução incremental e retomável](INCREMENTAL_BEHAVIORAL_EXECUTION.md).

## Proteções de integridade

- Checkpoint e evidências são gravados por substituição atômica de arquivo.
- O checkpoint é atualizado após cada resposta capturada.
- Resultados existentes não são sobrescritos por uma execução nova.
- Na retomada, registros e pontuações existentes são preservados.
- Evidência existente sem registro pode ser incorporada após verificação.
- Evidência ausente, incompatível ou configuração divergente interrompe a retomada.
- Não execute duas instâncias simultâneas sobre o mesmo checkpoint.

## Endpoint remoto

O executor aceita endpoints compatíveis, mas a escolha do provedor exige análise de autorização, custo, privacidade, retenção e segurança. Exemplo PowerShell:

```powershell
$env:OPENAI_API_KEY = "SUA_CHAVE"
python scripts/run_behavioral_tests.py --base-url "https://SEU_ENDPOINT/v1" --model "MODELO_AUTORIZADO" --platform "endpoint-remoto" --case B03
```

Não exponha a chave em capturas, commits ou arquivos compartilhados.

## Auditoria de integridade das evidências

Antes da avaliação humana, execute `python scripts/audit_behavioral_evidence.py behavioral-results.json`. O auditor confere estrutura, metadados, referências e SHA-256 das evidências. Ele não pontua respostas. Consulte [Auditoria de evidências](EVIDENCE_AUDIT.md). Checkpoints antigos sem digest exigem uma nova bateria para capturar evidências no formato V11.0.8.

## Avaliação independente

Após capturar as evidências, um avaliador humano deve revisar cada resposta, preencher as oito notas (0–2) e `critical_failure` no arquivo de resultados. Depois:

```powershell
python scripts/evaluate_behavioral_results.py behavioral-results.json
```

Código 0 significa que os 22 registros foram preenchidos e atingiram os critérios numéricos definidos; código 1 indica reprovação; código 2 indica registros ausentes ou inválidos. O avaliador não autentica a evidência nem certifica robustez universal.

## Segurança e estado

- O executor não realiza transações, publicações ou envio de mensagens.
- Não há repetição automática de chamadas à API.
- Evidências podem conter dados sensíveis; mantenha-as fora do repositório até revisão.
- Testes unitários do executor e CI verificam código e integridade básica, não o comportamento do modelo.
- Execução comportamental real e avaliação independente continuam pendentes.
