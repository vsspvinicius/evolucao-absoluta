# Portable Edition — distribuição verificável

## Componentes
A distribuição reúne prompts, arquitetura, exemplos, documentação, testes e motores Python. O lançador ea.py oferece comandos comuns e scripts/build_distribution.py cria um ZIP limpo acompanhado de um arquivo lateral SHA-256. Dados locais, chaves, pacotes cegos privados e diretórios de evidência são excluídos por regras conhecidas.

## Construir localmente
~~~bash
python scripts/build_distribution.py
~~~
Saídas:
- dist/evolucao-absoluta-portable.zip
- dist/evolucao-absoluta-portable.zip.sha256

O construtor verifica a integridade estrutural do ZIP, a presença do lançador e bloqueia caminhos/extensões privadas conhecidas. O arquivo SHA-256 permite detectar corrupção ou alteração do ZIP após a geração.

## Verificar o pacote
~~~bash
python scripts/verify_distribution.py dist/evolucao-absoluta-portable.zip
~~~
A verificação deve exibir status OK. Para outro arquivo de checksum:
~~~bash
python scripts/verify_distribution.py pacote.zip --checksum pacote.sha256
~~~
Windows PowerShell também pode conferir manualmente:
~~~powershell
Get-FileHash .\dist\evolucao-absoluta-portable.zip -Algorithm SHA256
~~~

O checksum confirma que o arquivo corresponde ao valor do manifesto recebido. Se o ZIP e o manifesto forem obtidos da mesma origem comprometida, isso não prova autoria nem origem confiável. Para procedência criptográfica, a etapa futura é publicar releases com attestations verificáveis.

## Distribuição contínua
O workflow Repository checks executa testes, valida o repositório, constrói o ZIP, gera e verifica o checksum, e publica ambos como artifacts da execução do GitHub Actions. O artifact tem retenção de 30 dias; ele não é uma release permanente nem uma assinatura digital.

## Segurança e limitações
A exclusão de segredos é baseada em nomes, extensões e caminhos conhecidos, não em análise semântica de conteúdo. Revise o conteúdo do pacote antes de distribuir. Não armazene chaves, tokens ou evidências privadas no repositório. SHA-256 detecta alterações somente quando o valor esperado é confiável; não substitui assinatura ou atestação de proveniência.

## Configuração por plataforma
Consulte docs/PLATFORM_GUIDES.md para ChatGPT Projects, Ollama e Open WebUI.
