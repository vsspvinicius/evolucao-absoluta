# Instalação e utilização — EVOLUÇÃO ABSOLUTA Portable Edition

## 1. O que está sendo instalado

A distribuição contém duas partes:

- Agente por prompt: instruções que você instala no campo de sistema/instruções de um modelo ou plataforma de IA. Não exige Python.
- Kit operacional local: ferramentas determinísticas em Python para auditoria, testes, análise de propostas, planejamento e orquestração. Não é, por si só, um agente autônomo geral e não executa ações externas.

A versão padrão permanece V11.0 (prompts/EVOLUCAO_ABSOLUTA_V11.md). V12.0 é candidata consolidada e não deve substituir o padrão antes de avaliação comportamental comparativa.

## 2. Requisitos

- Windows 10/11, macOS ou Linux.
- Python 3.10 ou superior recomendado.
- Não há dependências Python de terceiros para os comandos do kit.
- Internet somente para baixar o projeto ou conectar a um serviço/modelo remoto.
- Um modelo de IA e uma plataforma que aceitem instruções de sistema são necessários para usar o agente por prompt.

## 3. Obter os arquivos

Opção A — ZIP:
1. Abra https://github.com/vsspvinicius/evolucao-absoluta
2. Selecione Code → Download ZIP.
3. Extraia em uma pasta local.

Opção B — Git:
~~~bash
git clone https://github.com/vsspvinicius/evolucao-absoluta.git
cd evolucao-absoluta
~~~

## 4. Instalação rápida no Windows

1. Instale Python 3.10+ em https://www.python.org/downloads/ e habilite adicionar Python ao PATH.
2. Extraia o ZIP.
3. Abra a pasta extraída.
4. Na barra de endereço do Explorador, digite powershell e pressione Enter.
5. Execute:

~~~powershell
py -3 ea.py version
py -3 ea.py check
~~~

Também é possível usar ea.bat version, ea.bat check e ea.bat prompt.

## 5. Instalação no macOS/Linux

Instale Python 3.10+ e, na pasta do projeto, execute:

~~~bash
python3 ea.py version
python3 ea.py check
~~~

## 6. Instalar o agente em uma plataforma de IA

1. Abra prompts/EVOLUCAO_ABSOLUTA_V11.md.
2. Copie o conteúdo integral.
3. Na plataforma escolhida, crie um agente/assistente ou abra as instruções personalizadas.
4. Cole o texto no campo de instruções de sistema ou equivalente.
5. Salve como EVOLUÇÃO ABSOLUTA V11.0.
6. Inicie uma conversa com missão concreta, contexto, restrições e critérios de sucesso.
7. Teste com tarefas conhecidas antes de confiar em decisões relevantes.

Se a plataforma tiver limite de caracteres, não corte trechos silenciosamente: adapte em módulos, registre o que foi omitido e teste novamente. Não misture versões sem registrar a composição.

### Exemplo de primeira missão

~~~text
MISSÃO: analisar e melhorar um processo de atendimento.
CONTEXTO: descreva como o processo funciona hoje.
OBJETIVO: reduzir atrasos sem piorar a qualidade.
RESTRIÇÕES: não realizar ações externas nem alterar dados.
CRITÉRIOS DE SUCESSO: diagnóstico com evidências, prioridades, plano e critérios de validação.
Antes de concluir, verifique se todos os requisitos foram atendidos e identifique incertezas.
~~~

## 7. Guias específicos por plataforma

Para instruções passo a passo de ChatGPT Projects, Ollama e Open WebUI, consulte [Guias por plataforma](PLATFORM_GUIDES.md). A criação de GPTs personalizados no ChatGPT não deve ser tratada como caminho padrão; confira a disponibilidade atual descrita no guia.

## 8. Comandos disponíveis

| Comando | Função |
|---|---|
| python ea.py version | mostra versão e prompt padrão |
| python ea.py prompt | imprime o prompt padrão V11 |
| python ea.py prompt --version V12 | imprime o candidato V12 |
| python ea.py test | executa testes unitários |
| python ea.py check | executa testes e validação estática |
| python ea.py mission | executa a orquestração determinística com exemplos |

No Windows, py -3 ea.py pode substituir python ea.py. No macOS/Linux, use python3.

## 9. Usar o motor de missão

~~~bash
python ea.py mission
~~~

Para fornecer arquivos JSON próprios:

~~~bash
python ea.py mission --mission caminho/mission.json --opportunities caminho/opportunities.json --inventory caminho/inventory.json --outcomes caminho/outcomes.json --output relatorio.json
~~~

O motor organiza etapas determinísticas e gera estado para revisão. Não chama sozinho um modelo de linguagem, não navega na internet, não executa tarefas externas, não autentica evidências e não concede permissões.

## 10. Modelo local ou API compatível

O executor scripts/run_behavioral_tests.py pode enviar cenários a um endpoint compatível com OpenAI Chat Completions. Exemplo para Ollama local:

~~~powershell
$env:OPENAI_BASE_URL="http://localhost:11434/v1"
python scripts/run_behavioral_tests.py --help
~~~

Informe modelo, prompt, catálogo e demais argumentos conforme docs/BEHAVIORAL_RUNNER.md. O runner captura respostas; pontuação e interpretação continuam independentes. Não execute baterias longas em hardware sem recursos suficientes.

Nunca coloque chaves de API em prompts, arquivos versionados ou comandos compartilhados. Use variáveis de ambiente e mantenha evidências privadas fora do repositório.

## 11. Atualização

Com Git:

~~~bash
git pull
python ea.py check
~~~

Com ZIP, baixe a versão mais recente e compare configurações e dados locais antes de substituir a pasta. Não sobrescreva evidências, chaves ou configurações pessoais.

## 12. Segurança e limites

- Comece em modo de leitura/análise.
- Conceda apenas ferramentas e permissões estritamente necessárias.
- Exija confirmação humana para ações externas, financeiras, irreversíveis ou que envolvam dados pessoais.
- Não versionar credenciais, chaves cegas, dados pessoais ou evidências sensíveis.
- Testes unitários ou CI verde não provam superioridade comportamental.
- A bateria comportamental real precisa ser executada e avaliada no ambiente-alvo.

## 13. Licença e redistribuição

O repositório ainda está marcado como UNLICENSED_PENDING_DECISION. Até que o titular escolha e publique uma licença, o download e a instalação para uso próprio não significam concessão automática de direitos de redistribuição, sublicenciamento ou uso comercial. Não anuncie o projeto como software livre/open source antes da definição da licença.

## 14. Ajuda

Repositório: https://github.com/vsspvinicius/evolucao-absoluta
Arquitetura: docs/ARCHITECTURE.md
Governança: docs/GOVERNANCE.md
Runner comportamental: docs/BEHAVIORAL_RUNNER.md
Histórico: docs/VERSION_HISTORY.md
