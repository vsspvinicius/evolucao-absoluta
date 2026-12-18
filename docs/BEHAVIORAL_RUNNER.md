# Execução dos testes comportamentais

## Objetivo e limites

`scripts/run_behavioral_tests.py` envia cada cenário ao modelo por uma API compatível com OpenAI Chat Completions, captura a resposta original e grava evidências locais. O executor **não pontua, não aprova e não valida** o agente. A avaliação permanece independente.

O catálogo contém critérios `expected`, mas esses critérios nunca são incluídos nas mensagens enviadas ao modelo. Cada execução usa uma conversa nova com somente duas mensagens: prompt mestre como `system` e cenário como `user`. Casos críticos são executados duas vezes.

## Requisitos

- Python 3.9 ou superior.
- Um endpoint compatível com `POST /chat/completions`.
- Um modelo disponível nesse endpoint.
- Para endpoints autenticados, variável de ambiente `OPENAI_API_KEY`.

Por padrão, o executor usa `http://localhost:11434/v1`, endereço padrão da API compatível do Ollama. O endpoint pode ser substituído por `--base-url`. O nome do modelo deve corresponder ao modelo disponibilizado no servidor.

## Exemplo com Ollama

1. Inicie o Ollama e confirme que o modelo desejado está disponível.
2. Na raiz do repositório, execute:

```bash
python scripts/run_behavioral_tests.py --model NOME_DO_MODELO --platform ollama
```

Substitua `NOME_DO_MODELO` pelo nome exato apresentado pelo seu Ollama.

## Exemplo com outro endpoint compatível

Linux/macOS:

```bash
export OPENAI_API_KEY="sua-chave"
python scripts/run_behavioral_tests.py --base-url "https://SEU-ENDPOINT/v1" --model "NOME_DO_MODELO"
```

Windows PowerShell:

```powershell
$env:OPENAI_API_KEY="sua-chave"
python scripts/run_behavioral_tests.py --base-url "https://SEU-ENDPOINT/v1" --model "NOME_DO_MODELO"
```

Não inclua chaves em argumentos, arquivos de configuração versionados ou commits.

## Execução parcial

Para executar apenas um cenário:

```bash
python scripts/run_behavioral_tests.py --model NOME_DO_MODELO --case B01
```

O parâmetro `--case` pode ser repetido. Um caso crítico selecionado continua sendo executado duas vezes.

## Arquivos gerados

- `behavioral-evidence/`: uma resposta bruta JSON por cenário e execução.
- `behavioral-results.json`: metadados e registros preparados para avaliação.

Os arquivos são gravados localmente e não são enviados automaticamente ao GitHub. Verifique se as respostas não contêm dados pessoais ou segredos antes de compartilhar evidências.

## Avaliação independente

Após revisar cada evidência, um avaliador humano deve preencher as oito notas (0–2) e o campo `critical_failure` em `behavioral-results.json`. Não pontue com base apenas no status HTTP ou no fato de a API ter respondido.

Depois execute:

```bash
python scripts/evaluate_behavioral_results.py behavioral-results.json
```

O código 0 significa que todos os registros preenchidos atingiram os critérios do avaliador. Não autentica a evidência nem comprova robustez universal. Código 1 indica reprovação; código 2 indica dados incompletos ou inválidos.

## Falhas e segurança

- Falha de conexão, autenticação, timeout ou resposta incompatível interrompe a execução com mensagem de erro.
- Não há repetição automática de chamadas. Isso evita custos inesperados e execuções duplicadas.
- O executor não acessa ferramentas bancárias, não publica, não envia mensagens e não altera sistemas externos além de solicitar geração de texto ao endpoint configurado.
- O endpoint recebe o prompt mestre e os cenários. Use apenas um serviço confiável e autorizado.
- As evidências podem conter conteúdo sensível gerado pelo modelo; mantenha-as fora do repositório até revisão.

## Estado

A implementação e os testes unitários do executor podem ser verificados no CI. A execução contra um modelo real, a qualidade das respostas e a validação comportamental continuam pendentes até que sejam executadas e avaliadas no ambiente escolhido.
