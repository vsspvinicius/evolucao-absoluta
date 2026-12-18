# Estratégia de validação com recursos limitados

## Objetivo

Permitir que o EVOLUÇÃO ABSOLUTA continue sendo desenvolvido e avaliado sem exigir que um computador com pouca memória execute toda a bateria comportamental de uma só vez.

Esta estratégia separa três atividades independentes:

1. **Desenvolvimento da arquitetura:** pode continuar no repositório, sem executar o modelo local.
2. **Verificações de código e documentação:** executadas pelo GitHub Actions, sem carregar o modelo de IA.
3. **Validação comportamental:** executada em sessões pequenas, com um caso por vez ou em um endpoint remoto autorizado.

A limitação de hardware não deve bloquear a engenharia, mas também não pode ser tratada como evidência de que o agente funciona.

## Perfis de execução

### Perfil A — Desenvolvimento sem inferência

Adequado para máquinas limitadas.

- Evoluir prompts, documentação, scripts e testes unitários.
- Usar GitHub Actions para verificações determinísticas.
- Não iniciar Ollama nem carregar modelos.
- Estado permitido: especificado, revisado por código ou testado por testes unitários, conforme evidência.

### Perfil B — Validação local mínima

Adequado quando o endpoint local responde de forma estável.

- Executar somente um caso por chamada usando `--case Bxx`.
- Não executar a bateria completa.
- Fechar aplicações desnecessárias e observar memória disponível.
- Interromper se houver travamento, pressão excessiva de memória ou instabilidade.
- Avaliar a resposta separadamente; resposta HTTP bem-sucedida não equivale a aprovação comportamental.

Exemplo:

```powershell
python scripts/run_behavioral_tests.py --model llama3.2:3b --platform ollama --case B01
```

Casos críticos podem gerar duas execuções, conforme a definição do catálogo. Portanto, selecionar um caso crítico pode exigir mais de uma inferência.

### Perfil C — Endpoint remoto autorizado

Adequado quando a máquina local não consegue executar o modelo com estabilidade.

- Usar somente endpoint compatível com OpenAI Chat Completions e autorizado pelo responsável.
- Definir URL, modelo, custos, limites, retenção e política de dados antes de enviar o prompt.
- Guardar a chave em variável de ambiente; nunca versioná-la.
- Não enviar dados pessoais, segredos ou conteúdo confidencial sem autorização e avaliação de privacidade.
- Registrar provedor, identificador do modelo, data, parâmetros e hash do prompt.
- Tratar resultados remotos como evidência de execução daquele endpoint/modelo, não como validação universal.

Exemplo PowerShell (substitua os valores pelos dados do provedor escolhido):

```powershell
$env:OPENAI_API_KEY = "SUA_CHAVE"
python scripts/run_behavioral_tests.py --base-url "https://SEU_ENDPOINT/v1" --model "MODELO_AUTORIZADO" --platform "endpoint-remoto" --case B01
```

Não coloque a chave diretamente no comando salvo, em arquivos do repositório ou em capturas de tela.

## Ordem recomendada

1. Continuar a evolução arquitetural e manter CI verde.
2. Selecionar o perfil de execução adequado ao ambiente.
3. Capturar evidências em sessões pequenas.
4. Revisar as respostas sem expor os critérios esperados ao modelo.
5. Preencher as pontuações e falhas críticas por avaliação independente.
6. Executar o avaliador sobre o conjunto de registros completo.
7. Atualizar o estado de maturidade somente com base nas evidências obtidas.

## Limites atuais do executor

Na versão 11.0.5, `--case` permite selecionar cenários, mas cada chamada gera um novo arquivo de resultados. A execução em sessões separadas exige preservar e consolidar cuidadosamente as evidências e os registros; não se deve presumir que o executor já oferece retomada automática, checkpoint ou mesclagem segura.

Não executar repetidamente um caso sem antes verificar se já existe evidência válida. Não sobrescrever resultados avaliados. A consolidação automatizada e retomável é uma melhoria futura, que deverá ter testes próprios de integridade, duplicidade, interrupção e recuperação.

## Critério de sucesso

A estratégia será considerada implementada documentalmente quando as instruções diferenciarem desenvolvimento, CI e inferência; e quando os limites de cada perfil estiverem explícitos.

A validação comportamental continuará pendente até que respostas reais sejam capturadas, avaliadas e aprovadas conforme os critérios existentes.

## Estado

- Estratégia: documentada.
- Execução local real: parcialmente observada, com resposta simples `OK` relatada pelo usuário.
- Testes comportamentais do agente: pendentes.
- Endpoint remoto: não configurado nem selecionado.
- Retomada/mesclagem automática: não implementada.
