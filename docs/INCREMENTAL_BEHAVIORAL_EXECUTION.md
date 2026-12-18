# Execução incremental e retomável dos testes comportamentais

## Objetivo

A partir da V11.0.7, o executor pode preservar um checkpoint entre sessões. Isso permite executar pequenos grupos de cenários sem perder as respostas capturadas anteriormente.

## Primeira sessão

Na raiz do repositório:

```powershell
python scripts/run_behavioral_tests.py --model llama3.2:3b --platform ollama --case B03
```

O executor cria:
- `behavioral-evidence/B03-run1.json`: resposta bruta;
- `behavioral-results.json`: checkpoint acumulado, com pontuações ainda vazias.

## Sessões seguintes

Para continuar usando o mesmo prompt, catálogo, endpoint e modelo:

```powershell
python scripts/run_behavioral_tests.py --model llama3.2:3b --platform ollama --case B04 --resume
```

Repita com o próximo caso. O argumento `--resume` exige um checkpoint existente e verifica se modelo, endpoint, hash do prompt e hash do catálogo correspondem à configuração original.

Também é possível pedir vários IDs numa sessão, repetindo `--case`:

```powershell
python scripts/run_behavioral_tests.py --model llama3.2:3b --platform ollama --case B03 --case B04 --resume
```

A carga de trabalho depende do número de execuções selecionadas. Casos marcados como críticos no catálogo são repetidos duas vezes.

## Proteções

- Sem `--resume`, o executor não sobrescreve um arquivo de resultados existente.
- Cada arquivo JSON é escrito em arquivo temporário e substituído atomicamente.
- O checkpoint é salvo depois de cada resposta capturada.
- Ao retomar, registros existentes são preservados; evidências são verificadas por ID, número da execução, modelo, hash do prompt e entrada do cenário.
- Evidência existente sem registro correspondente pode ser incorporada ao checkpoint após verificação, evitando uma nova chamada ao modelo.
- Configuração incompatível, evidência ausente ou evidência divergente interrompe a retomada com erro explícito.
- Pontuações e decisões de falha crítica já registradas são preservadas; o executor não as altera.

## Mudança de modelo, prompt ou catálogo

Não reutilize o mesmo checkpoint com configuração diferente. Inicie uma nova bateria com outro nome de saída e diretório de evidências, por exemplo:

```powershell
python scripts/run_behavioral_tests.py --model OUTRO_MODELO --output bateria-modelo-b.json --evidence-dir evidencias-modelo-b --case B03
```

## Limites conhecidos

- O checkpoint é um arquivo local. Não há sincronização automática entre computadores ou GitHub.
- Não há bloqueio contra dois executores simultâneos usando os mesmos arquivos. Execute apenas uma instância por checkpoint.
- Uma interrupção durante a gravação de evidência é protegida pela substituição atômica; uma interrupção entre evidência e checkpoint é recuperável pela incorporação verificada.
- A execução e a avaliação são etapas distintas. Resposta capturada não significa aprovação.
- Não envie evidências ao repositório antes de revisar privacidade e remover dados sensíveis.

## Avaliação

Quando todos os 22 registros esperados tiverem evidências, faça a avaliação humana independente, preencha as oito notas e a falha crítica, e então execute:

```powershell
python scripts/evaluate_behavioral_results.py behavioral-results.json
```

O avaliador continua sendo a autoridade para verificar completude e pontuação dos registros. Ele não autentica a qualidade da evidência nem certifica a capacidade universal do agente.
