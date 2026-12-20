# EVOLUÇÃO ABSOLUTA

**Arquitetura universal de análise, construção, melhoria contínua e evolução autoverificável.**

O EVOLUÇÃO ABSOLUTA reúne prompts, arquitetura documentada, ferramentas determinísticas e protocolos de avaliação. Pode ser usado em plataformas de IA que aceitem instruções de sistema; seu kit operacional também pode ser executado localmente com Python.

## Comece em 3 passos

1. Baixe em Code → Download ZIP ou clone: `git clone https://github.com/vsspvinicius/evolucao-absoluta.git`
2. Instale Python 3.10+ para usar o kit operacional (não é necessário para copiar apenas o prompt).
3. Na pasta do projeto, execute: `python ea.py check`.

**Guia completo:** docs/INSTALLATION.md. Guias de ChatGPT Projects, Ollama e Open WebUI: docs/PLATFORM_GUIDES.md.

## Duas formas de uso

- **Agente por prompt:** copie `prompts/EVOLUCAO_ABSOLUTA_V11.md` para as instruções de sistema. V11.0 é a versão padrão.
- **Kit operacional:** use `ea.py` para testar, validar e executar os motores determinísticos incluídos.

Comandos rápidos:

~~~bash
python ea.py version
python ea.py prompt
python ea.py test
python ea.py check
python ea.py mission
python scripts/build_distribution.py
python scripts/verify_distribution.py dist/evolucao-absoluta-portable.zip
python ea.py audit-verify runtime/execution-audit.sqlite3
python ea.py audit-pending runtime/execution-audit.sqlite3
~~~

No Windows, também há `ea.bat`; no macOS/Linux, execute `sh ea.sh`.

## Melhoria contínua do próprio projeto

A auditoria do processo de desenvolvimento verifica rastreabilidade, consistência documental, portabilidade, evidências de CI, segurança, simplicidade e reversibilidade. O relatório automático agrega os auditores existentes, aponta lacunas de mapeamento e registra o contexto CI sem confundir execução de testes com validação comportamental. O comparador histórico identifica regressões estruturadas entre relatórios, mediante linha de base escolhida explicitamente. Consulte [Auditoria da melhoria contínua](docs/CONTINUOUS_IMPROVEMENT_AUDIT.md) e [Auditoria automática de saúde](docs/PROJECT_HEALTH_AUDIT.md).

## O que contém

- `prompts/`: linhagem histórica, reconstruções identificadas e prompts candidatos.
- `architecture/`: contratos, inventário de capacidades, dependências e exemplos JSON.
- `scripts/`: motores determinísticos, auditorias, runtime de adaptadores com gateway e verificação independente, execução comportamental, construção e verificação do pacote.
- `tests/`: testes unitários e cenários comportamentais.
- `docs/`: instalação, arquitetura, governança, avaliação e histórico.
- `manifest.json`: metadados e versão.

## Estado de maturidade

Versão do repositório: **12.5.0**. Prompt padrão: **V11.0**. V12.0 é candidato, não validado como superior. Testes automatizados verificam código e contratos implementados; não provam por si só a qualidade do agente em qualquer modelo.

O runtime V12.10 integra contratos de adaptadores ao gateway e permite validação independente de evidências por um componente confiável do host. Os testes usam adaptadores simulados; não há conexão com serviços externos nem prova de operação no mundo real. O kit não é um agente autônomo geral: não concede permissões, não oferece sandbox e não cria memória persistente independente da plataforma. Timeout declarado ainda não é imposto; resultados incertos permanecem pendentes e não são repetidos automaticamente.

## Integridade e proveniência

O construtor gera um arquivo SHA-256 ao lado do ZIP. Verifique o pacote com `python scripts/verify_distribution.py caminho/do/pacote.zip`. O checksum detecta alteração em relação ao valor esperado, mas não autentica a origem se pacote e checksum forem obtidos da mesma fonte comprometida.

O CI está configurado para validar seis combinações: Windows, macOS e Ubuntu com Python 3.10 e 3.13. O workflow de release gera attestations assinadas e publica ZIP/checksum quando uma tag versionada é enviada. Consulte [Distribuição](docs/DISTRIBUTION.md). A configuração ainda precisa passar pela primeira execução multiplataforma e por uma release candidata; não há release V12.6 publicada.

## Segurança

A exclusão de segredos usa caminhos e extensões conhecidos; revise o pacote antes de distribuir. Não versionar chaves, credenciais, pacotes cegos privados, dados pessoais ou evidências sensíveis. Começar com permissões mínimas e exigir aprovação humana para ações externas ou irreversíveis.

## Licença

O projeto permanece sem licença publicada (`UNLICENSED_PENDING_DECISION`). Não o anuncie como open source nem redistribua comercialmente até a licença ser definida pelo titular. Consulte docs/INSTALLATION.md.


### Resiliência V12.11 (em validação)
Limites cumulativos de chamadas agora podem persistir entre reinicializações; consulte [documentação V12.11](docs/V12_11_RESILIENCE.md). A validação CI desta etapa ainda está pendente.

### V12.11.2 — Fencing de reconciliação (em validação)
A reconciliação concorrente usa leases e fencing tokens persistidos no SQLite; eventos de reconciliação rejeitam tokens obsoletos. Consulte [V12.11 Resiliência](docs/V12_11_RESILIENCE.md) e [controle de reconciliação](docs/RECOVERY_COORDINATOR.md). CI ainda pendente.

A V12.11.3 também reforça as transições válidas da auditoria, impedindo estados contraditórios pelo fluxo normal de gravação. Ainda aguarda CI.

### V12.11.4 — Testes de crash (em validação)
Os testes agora cobrem falha ao persistir o início da execução e morte abrupta durante o adaptador, incluindo recuperação da pendência e bloqueio de repetição por idempotência. A etapa aguarda CI.
