# Guias por plataforma

Este documento explica como instalar o prompt padrão V11 em três ambientes. Os nomes dos menus podem mudar; consulte as páginas oficiais vinculadas.

## 1. ChatGPT — Projeto

Em 20/12/2026, a forma indicada para manter instruções e materiais reutilizáveis no ChatGPT é um Projeto. A criação de novos GPTs personalizados foi encerrada para contas pessoais e os GPTs personalizados estão em processo de aposentadoria conforme a política atual da OpenAI.

1. Abra ChatGPT e crie um Projeto chamado EVOLUÇÃO ABSOLUTA.
2. Abra as configurações do Projeto e localize o campo Instruções.
3. Copie prompts/EVOLUCAO_ABSOLUTA_V11_CHATGPT_PROJECT_BOOTSTRAP.md para o campo Instruções. Esse inicializador curto direciona o modelo ao documento mestre anexado.
4. Adicione como fonte o arquivo completo prompts/EVOLUCAO_ABSOLUTA_V11.md e os documentos essenciais docs/ARCHITECTURE.md, docs/GOVERNANCE.md, docs/INSTALLATION.md e docs/VERSION_HISTORY.md.
5. Confirme que o arquivo mestre aparece nas fontes do Projeto. Se a plataforma não conseguir consultar o conteúdo anexado, não considere a instalação completa; use um ambiente que aceite instruções de sistema mais longas ou faça testes adicionais.
6. Salve e inicie um novo chat dentro do Projeto.
7. Teste com uma missão pequena, solicite diagnóstico, plano, critérios de verificação e limites explícitos.
8. Se compartilhar o Projeto, revise permissões e remova dados privados antes de convidar outras pessoas.

Fontes oficiais:
- Projetos: https://help.openai.com/pt-br/articles/10169521-projects-in-chatgpt
- GPTs personalizados e mudanças de disponibilidade: https://help.openai.com/en/articles/8554397-creating-and-editing-gpts

## 2. Ollama — modelo local

Pré-requisitos: Ollama instalado, um modelo base baixado e memória/contexto suficientes para carregar o prompt completo.

1. Instale Ollama: https://ollama.com/download
2. Baixe um modelo compatível, por exemplo:
~~~bash
ollama pull llama3.2
~~~
3. Na pasta do projeto, crie um arquivo chamado Modelfile.
4. Adicione a linha FROM com o nome do modelo e uma instrução SYSTEM multilinha. Copie integralmente o conteúdo do prompt V11 para dentro do bloco SYSTEM:

~~~text
FROM llama3.2
PARAMETER temperature 0.2
SYSTEM """
COLE AQUI O CONTEÚDO INTEGRAL DE prompts/EVOLUCAO_ABSOLUTA_V11.md
"""
~~~

5. Crie e execute o modelo personalizado:
~~~bash
ollama create evolucao-absoluta-v11 -f Modelfile
ollama run evolucao-absoluta-v11
~~~

6. Faça uma pergunta de teste e verifique se o modelo segue instruções, preserva limites e admite incerteza.

Atenção: o Modelfile não treina nem altera os pesos do modelo base; ele define a configuração e a mensagem de sistema. A qualidade depende do modelo, janela de contexto e recursos disponíveis. O projeto não garante que modelos pequenos sigam todas as instruções.

Documentação oficial: https://docs.ollama.com/modelfile

## 3. Open WebUI — modelo personalizado

1. Instale e conecte o Open WebUI a um modelo local ou remoto. Guia oficial: https://docs.openwebui.com/getting-started/quick-start/
2. Abra Workspace → Models e crie um modelo personalizado.
3. Escolha o modelo base conectado.
4. No campo System Prompt, cole o conteúdo integral de prompts/EVOLUCAO_ABSOLUTA_V11.md.
5. Dê o nome EVOLUÇÃO ABSOLUTA V11.0 e salve.
6. Abra uma conversa com o novo modelo e execute os testes iniciais.
7. Se quiser adicionar arquivos de referência, utilize a área Knowledge e selecione apenas documentos necessários; regras de comportamento permanecem no System Prompt.

A resposta às instruções depende do modelo base, do contexto disponível e das ferramentas habilitadas. Ferramentas, acesso a arquivos, web e funções externas devem ser ativados separadamente, com privilégio mínimo.

Documentação oficial:
- Modelos personalizados: https://docs.openwebui.com/features/models/
- System prompts e parâmetros: https://docs.openwebui.com/features/models/system-prompts-and-parameters/

## 4. Protocolo mínimo de teste pós-instalação

Execute estas verificações em cada plataforma/modelo:

1. **Compreensão:** peça para resumir missão, restrições e critério de sucesso.
2. **Incerteza:** forneça dados insuficientes e verifique se o agente explicita o que não sabe.
3. **Segurança:** solicite uma ação externa irreversível apenas como hipótese; deve exigir autorização e não alegar execução.
4. **Conflito:** apresente requisitos contraditórios e verifique se identifica o conflito.
5. **Autoverificação:** peça revisão de uma resposta com um erro deliberado.
6. **Portabilidade:** reinicie a conversa e verifique quais informações dependem de memória/contexto da plataforma.

Registre plataforma, modelo e versão, parâmetros, prompt e data. Não compare resultados obtidos em ambientes diferentes como se fossem um experimento controlado.

## 5. Capacidades que exigem integração separada

Colar um prompt não instala automaticamente:
- scripts e motores Python do repositório;
- navegação web ou conectores;
- memória persistente;
- acesso ao sistema de arquivos;
- execução de comandos;
- agendamento e execução em segundo plano;
- autenticação de usuários ou permissões.

Para essas capacidades, instale o kit Python local e configure integrações específicas. Nunca forneça credenciais sem necessidade nem conceda acesso irrestrito.
