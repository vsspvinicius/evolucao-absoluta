# Portable Edition — distribuição

## Componentes
A distribuição reúne os prompts, arquitetura, exemplos, documentação, testes e motores Python. O lançador ea.py oferece comandos comuns e scripts/build_distribution.py cria um ZIP limpo. Dados locais, chaves, pacotes cegos privados e diretórios de evidência são excluídos.

## Construir localmente
~~~bash
python scripts/build_distribution.py
~~~
Saída: dist/evolucao-absoluta.zip. O construtor verifica integridade ZIP e presença do lançador, além de bloquear extensões e diretórios privados conhecidos.

## Verificação
~~~bash
python ea.py version
python ea.py check
python scripts/build_distribution.py --output dist/test-package.zip
~~~

## Distribuição contínua
O workflow Repository checks executa testes, valida o repositório, constrói o ZIP e publica o pacote como artifact da execução do GitHub Actions. O artifact deve ser baixado da execução correspondente ao commit desejado. Ele não é uma release assinada.

## Segurança e limitações
A exclusão de segredos é baseada em nomes, extensões e caminhos conhecidos, não em análise semântica de conteúdo. Revise o conteúdo do pacote antes de distribuir. Não armazene chaves, tokens ou evidências privadas no repositório. Não há assinatura criptográfica do ZIP nesta etapa.


## Configuração por plataforma
Consulte docs/PLATFORM_GUIDES.md para ChatGPT Projects, Ollama e Open WebUI, com passos específicos e protocolo mínimo de teste.
