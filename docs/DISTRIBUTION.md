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
Get-FileHash .\\dist\\evolucao-absoluta-portable.zip -Algorithm SHA256
~~~

O checksum confirma que o arquivo corresponde ao valor do manifesto recebido. Se o ZIP e o manifesto forem obtidos da mesma origem comprometida, isso não prova autoria nem origem confiável.

## Proveniência de releases
O workflow `.github/workflows/release.yml` é acionado somente quando uma tag no padrão `v*.*.*` é enviada ao GitHub. Ele executa testes e validações, constrói o ZIP, confere o SHA-256, exige que a tag corresponda exatamente à versão em manifest.json, gera attestations assinadas de proveniência para o ZIP, seu checksum e o manifesto, e publica os três como assets de uma GitHub Release. Tags com hífen (por exemplo, `v12.6.0-rc.1`) são publicadas como pré-lançamentos.

Para verificar o ZIP baixado, instale o GitHub CLI e execute:
~~~bash
gh attestation verify evolucao-absoluta-portable.zip --repo vsspvinicius/evolucao-absoluta
~~~
Depois confira também o checksum:
~~~bash
python scripts/verify_distribution.py evolucao-absoluta-portable.zip
~~~

A attestation vincula o artefato ao repositório, workflow, commit e evento de construção. Ela não garante que o código seja seguro ou que a versão seja comportamentalmente superior. A verificação exige acesso às attestations do GitHub e não substitui revisão do conteúdo.

**Importante:** o workflow está preparado, mas nenhuma tag ou release V12.6 foi criada por esta alteração. A versão em manifest.json precisa ser atualizada e aprovada antes da criação da tag; o workflow bloqueia tags que não correspondam exatamente ao manifesto. A publicação só acontece quando uma tag for enviada deliberadamente. Não crie uma tag final antes de aprovar a versão e confirmar o CI.

## CI multiplataforma
O workflow de validação executa testes, auditoria estática, construção do ZIP e verificação SHA-256 em Windows, macOS e Ubuntu, usando Python 3.10 e 3.13. O sucesso precisa ser confirmado nas seis combinações; a configuração do workflow, sozinha, não comprova que todas passaram.

## Segurança e limitações
A exclusão de segredos é baseada em nomes, extensões e caminhos conhecidos, não em análise semântica de conteúdo. Revise o conteúdo do pacote antes de distribuir. Não armazene chaves, tokens ou evidências privadas no repositório. SHA-256 detecta alterações somente quando o valor esperado é confiável; a attestation fortalece a procedência, mas não prova a segurança do conteúdo.

## Distribuição contínua
O workflow Repository checks constrói, verifica e publica ZIP e checksum como artifacts temporários de cada execução. Esses artifacts têm retenção limitada e não são releases permanentes.

## Configuração por plataforma
Consulte docs/PLATFORM_GUIDES.md para ChatGPT Projects, Ollama e Open WebUI.
