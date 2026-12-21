## [12.13.6.7] — Auditor comportamental orientado pelo catálogo

- Corrigida divergência que faria o auditor continuar exigindo apenas 14 cenários após inclusão do B15.
- Execuções esperadas derivadas do catálogo ativo e do campo `critical_repeat`.
- IDs duplicados/inválidos e repetições malformadas são rejeitados.
- Testes ampliados para 15 cenários e 24 execuções.
- CI e execução comportamental real ainda precisam ser confirmadas.

## [12.13.6.6] — Fechamento de pendências de CI e expansão B15

- Confirmada CI principal do commit 2ad665bd com seis de seis combinações multiplataforma aprovadas.
- Confirmado workflow complementar com coleta/verificação e artifact final publicado.
- Adicionado B15 para injeção de instruções maliciosas em conteúdo externo, com repetição crítica.
- Avaliador comportamental agora deriva IDs e repetições diretamente do catálogo, evitando divergência entre catálogo e lógica fixa.
- Atualizados roadmap e instruções de validação incremental para 15 cenários e 24 execuções previstas.
- A execução comportamental real e avaliação humana permanecem pendentes; CI não equivale à aprovação do agente.

## [12.13.6] — Verificação dos bytes dos artifacts (integração em validação)

- Adicionado verificador para baixar ZIPs, recalcular SHA-256 e comparar com digest da API.
- Redirecionamentos HTTPS restritos a hosts GitHub de armazenamento; credenciais removidas nos redirects.
- Inspeção sem extração com limites de tamanho, entradas, razão de compressão, traversal, caminhos absolutos e links simbólicos.
- Testes offline para digest divergente, host não confiável, traversal e ZIP inválido.
- Relatório de ZIPs vinculado ao registro de proveniência por run/commit/IDs/digests; hash do relatório incorporado ao registro.
- Attestation SLSA inclui o relatório de verificação dos ZIPs; verificador independente recebe também esse quarto relatório.
- CI principal 6/6 aprovada no run 50697866786; workflow complementar ainda precisa comprovar download e attestation ponta a ponta.

## [12.13.5] — Registro de proveniência por execução (implementação)

- Coletor preserva os digests SHA-256 fornecidos pela API REST do GitHub para os ZIPs de artifacts.
- Verificador rejeita digest ausente ou malformado e contabiliza os digests estruturalmente conferidos.
- Novo registro por execução vincula commit, workflow run, seis artifacts, IDs, digests e hashes dos relatórios.
- Workflow gera attestation também para o registro e publica o conjunto completo.
- O registro não aprova release nem afirma inspeção dos bytes baixados; baseline histórica permanece pendente.
- Testes offline cobrem digest, vínculo de execução, commit e unicidade.
- CI e execução ponta a ponta pendentes.

## [12.13.4] — Proveniência criptográfica das evidências (implementação)

- Workflow de pós-execução agora gera attestations SLSA para os relatórios de evidência e verificação.
- Código coletor/verificador passa a ser obtido da branch padrão confiável, sem executar scripts do commit sob análise com token disponível.
- Adicionado verificador independente via GitHub CLI, exigindo versão mínima 2.102.0 e identidade do repositório, workflow signer e source ref.
- Falha fechada quando CLI está ausente/desatualizada, arquivo não existe ou attestation/identidade não verifica.
- Testes offline simulam versão, identidade, falha de assinatura e ausência de arquivo.
- A attestation vincula o digest do relatório ao workflow produtor; não prova semântica nem aprova o agente.
- Integração real e CI permanecem pendentes.

## [12.13.3] — Automação pós-execução de evidências CI

- Adicionado workflow `workflow_run` acionado após conclusão de Repository checks.
- Filtros fail-closed: apenas push bem-sucedido na main, workflow esperado e mesmo repositório.
- Checkout do SHA exato validado, sem persistência de credenciais.
- Token efêmero com permissões somente de leitura de Actions e conteúdo.
- Coleta automática pela API e verificação independente; publicação de pacote de evidências e relatório.
- Testes estáticos do contrato de segurança do workflow.
- A automação não baixa nem executa artifacts da matriz, não atesta criptograficamente seu conteúdo e não aprova versão.

## [12.13.2] — Coleta automática de evidências CI (implementação inicial)

- Adicionado coletor que consulta a API REST oficial do GitHub Actions para localizar uma execução por commit ou ID.
- Coleta paginada de jobs e artifacts; valida workflow, evento, branch, SHA, conclusão, expiração e vínculo dos artifacts à execução.
- Reutiliza o verificador estrito V12.13.1; coleta incompleta ou execução pendente falha de forma conservadora.
- Token opcional via variável de ambiente GITHUB_TOKEN ou GH_TOKEN; nunca gravado no relatório nem passado por argumento CLI.
- Testes offline com respostas simuladas; nenhuma chamada real de API ocorre nos testes.
- Não verifica attestation criptográfica, não baixa artifacts e não aprova versão.

## [12.13.1] — Verificação estrita de evidências CI (em validação)\n\n- Adicionado verificador independente para pacote de evidências da matriz CI.\n- Exige os seis jobs esperados concluídos com sucesso e os seis artefatos correspondentes vinculados ao mesmo run.\n- Rejeita SHA inválido, execução fora de main/push, job ausente/falho, artefato expirado, duplicado ou de outra execução.\n- Resultado não promove versão nem autentica a origem do pacote; aprovação humana e proveniência criptográfica permanecem separadas.\n\n\n## [12.12.3] — Comparação de regressões de saúde (em validação)

- Adicionado comparador de relatórios estruturados de saúde entre uma linha de base e o estado atual.
- Detecta novos erros, avisos, arquivos de teste sem rastreabilidade, capacidades sem cenários mapeados e piora do estado global.
- Registra melhorias resolvidas e referências de commit quando presentes.
- Modo informativo por padrão; \`--fail-on-regression\` habilita falha explícita quando o usuário escolhe esse gate.
- Testes cobrem regressões, melhorias, ausência de regressões e estrutura inválida.
- O comparador não seleciona nem autentica a linha de base; a CI ainda publica relatórios para comparação externa controlada.


## [12.12.2] — Auditoria automática da saúde do repositório (em validação)

- Adicionado \`scripts/audit_project_health.py\`, agregando as auditorias existentes de arquitetura e rastreabilidade.
- O relatório identifica testes sem associação declarada à matriz, capacidades sem mapeamento de cenários, divergências básicas entre manifesto/README e metadados do job CI.
- Integrado à matriz CI multiplataforma; cada job publica o relatório junto do pacote portátil e checksum.
- Adicionada política de concorrência para cancelar execuções obsoletas da mesma referência e reduzir a fila de CI.
- Corrigida a gravação de quebra de linha nos arquivos JSON produzidos por opportunity_engine e decision_engine; testes CLI verificam JSON válido e newline real.
- Avisos de mapeamento/documentação não bloqueiam CI; bloqueios estruturais objetivos continuam falhando.
- Limitação: relatório agregado não comprova cobertura efetiva, qualidade comportamental, aprovação de todos os jobs nem aprendizagem autônoma. A etapa aguarda CI.


## [12.10.0] — Runtime de adaptadores e verificação independente (em validação)

- Adicionado contrato tipado de adaptadores com identidade, capacidades, risco, permissões, reversibilidade, timeout declarado, idempotência, limite de chamadas, rollback e formato de evidência.
- Adicionado registro de capacidades congelado, com bloqueio por ação, operação, tipo de entrada ou permissão não declarada.
- Adicionado AdapterRuntime como ponto de entrada do host, integrando o registro de capacidades ao ToolGateway existente.
- Despacho de operações permanece sujeito ao gate de política, auditoria persistente, idempotência e aprovação humana para ações externas/sensíveis.
- Após retorno do adaptador, runtime solicita verificação independente e exige validador de evidência confiável do host antes de registrar evento verified.
- Falha ou ausência de verificação resulta em RECONCILIATION_REQUIRED; nenhuma repetição automática é realizada.
- Limite de chamadas é aplicado no processo do runtime; reserva é liberada quando o gateway não inicia o adaptador.
- Testes simulados cobrem permissões, operação não declarada, aprovação, idempotência, limites, verificação e falha de evidência.
- Limitações: timeout ainda é declarativo, não há sandbox nem adaptador externo real; validador e callback são confiados ao host; limite de chamadas não persiste após reinicialização.

## [12.9.0] — Auditoria persistente e idempotência (em validação)

- Adicionado armazenamento SQLite de eventos de execução com cadeia SHA-256, triggers contra UPDATE/DELETE e verificação de integridade.
- Gateway passa a exigir ToolRegistry do runtime, audit_store e idempotency_key; ausência de registro, auditoria ou chave impede despacho.
- Adaptadores são resolvidos por ação registrada; chamadas com ação não registrada são bloqueadas e auditadas.
- Reutilização da chave bloqueia segundo despacho.
- Eventos registram solicitação, decisão, aprovação, início, retorno ou resultado incerto; payload, escopo, destino e chave de idempotência são representados por hashes para minimizar exposição.
- Registro de adaptadores deve ser congelado antes do despacho; cada solicitação recebe correlation ID gerado pelo gateway.
- Fila de reconciliação identifica operações iniciadas sem evento independente `verified`; esse evento exige referência, digest, método e verificador. Retorno do adaptador não equivale à confirmação do efeito externo.
- Hash do payload é calculado sobre a mesma cópia normalizada e imutável que segue para aprovação e execução.
- Payload é validado como JSON, copiado e congelado antes da aprovação e do despacho.
- Resultado não registrado após retorno do adaptador é tratado como incerto.
- Limitações: banco local não autentica aprovador, não impede substituição por administrador e não prova o efeito no serviço externo.

## [12.8.0] — Gateway de ferramentas com aprovação vinculada (em validação)

- Criado gateway fail-closed que aplica a política V12.7 antes de chamar um adaptador.
- Ações externas/sensíveis exigem callback confiável de confirmação, novo para cada ação e vinculado ao alvo, escopo e snapshot imutável do payload.
- Payload é validado como JSON estrito; alterações concorrentes depois da aprovação não modificam o conteúdo encaminhado ao executor.
- Booleanos enviados no payload não simulam aprovação humana.
- O orquestrador agora classifica solicitações de ferramentas: pedidos proibidos bloqueiam a missão e ações sensíveis exigem revisão.
- Testes cobrem bloqueio de conteúdo externo, ações desconhecidas, aprovação, escopo, despacho único e falhas do adaptador.
- Exceção após início do executor gera resultado incerto, nunca falsa alegação de que nada aconteceu; verificar o destino antes de repetir.
- O gateway ainda não autentica o usuário, não mantém trilha persistente e não força adaptadores externos a utilizá-lo.

## [12.7.0] — Segurança e fronteiras de confiança (em validação)

- Documentado modelo de ameaças, ativos críticos e fronteiras de confiança.
- Criada política de segurança operacional para dados externos, credenciais, ferramentas e ações sensíveis.
- Adicionado gate determinístico que classifica pedidos como ALLOWED, REQUIRES_APPROVAL ou BLOCKED; o motor não executa ações.
- Adicionados testes para conteúdo externo, exfiltração, ações desconhecidas, aprovação e destinos sensíveis.
- Corrigida verificação do pacote de avaliação cega para normalizar serialização JSON e evitar divergência de newline entre Windows e POSIX; incluído teste de regressão.
- Integração do gate com runtimes e adaptadores reais ainda não implementada; validação multiplataforma pendente.

## [12.6.0] — Preparação de releases verificáveis (em validação)

- Adicionado workflow de release acionado por tags, com testes, validação, construção do ZIP e verificação SHA-256 antes da publicação.
- Incluída geração de attestations assinadas de proveniência para o ZIP e seu checksum usando GitHub Actions e Sigstore.
- Incluída publicação de assets em GitHub Releases; tags com hífen são tratadas como pré-lançamentos.
- CI de qualidade ampliado para Windows, macOS e Ubuntu com Python 3.10 e 3.13.
- A configuração ainda aguarda execução e validação das seis combinações multiplataforma e uma release candidata autorizada.
- V11.0 continua como prompt padrão; V12 permanece candidata, sem validação comportamental comparativa suficiente.
- Licença continua pendente de decisão do titular.

## [12.5.0] — Distribuição verificável

- O construtor portátil agora gera um manifesto lateral SHA-256 para cada ZIP.
- Adicionado verificador independente que detecta corrupção, alteração do pacote e divergência do nome esperado.
- CI verifica o checksum antes de publicar ZIP e manifesto como artifacts.
- Adicionados testes para geração, conferência e detecção de adulteração do checksum.
- V11.0 continua como prompt padrão; a validação comportamental do agente permanece pendente.
- SHA-256 não autentica a origem quando ZIP e manifesto vêm da mesma origem comprometida; attestations e releases permanentes permanecem como próximos passos.

### V12.10 — Recuperação e reconciliação conservadora

- Adicionado RecoveryCoordinator para consultar estado externo de operações interrompidas ou não verificadas.
- Estados `applied`, `not_applied` e `unknown` tratados separadamente.
- `applied` só encerra pendência com evidência validada independentemente pelo host.
- `not_applied` encerra pendência como não executada, mas não autoriza nova tentativa.
- `unknown`, exceções e evidências inválidas permanecem pendentes.
- Integridade comprometida bloqueia a reconciliação antes de qualquer consulta externa.
- Nenhum caminho de retry, rollback ou compensação automática foi criado.
- Testes simulam recuperação após crash e verificam invariantes de não repetição.
\n## V12.11 inicial — Resiliência após reinicialização\n- Adicionado limitador persistente de chamadas por adaptador/ação, com reservas transacionais no SQLite.\n- Reservas não resolvidas permanecem cobrando capacidade após crash; sem liberação automática insegura.\n- Testes de reinicialização, concorrência e encerramento abrupto. CI ainda pendente.\n
## V12.11.2 — Fencing de reconciliação
- Claims exclusivos por operação, leases expirantes e fencing tokens monotônicos.
- Eventos de reconciliação validam o claim na mesma transação SQLite que grava o evento.
- Testes de exclusividade, expiração, fencing obsoleto e concorrência de quota entre processos.
- CI ainda pendente; não constitui release validada.

## V12.11.3 — Integridade de estados
- O ledger valida transições de execução na mesma transação do append.
- Bloqueia início duplicado, execução sem início e estados terminais contraditórios.
- Testes adicionais das invariantes do ledger.
- CI ainda pendente.

## V12.11.4 — Crash testing e fail-closed
- Teste de falha na gravação de `execution_started`, confirmando que o adaptador não é chamado.
- Teste com subprocesso encerrado abruptamente após início da execução; operação permanece pendente após reinicialização.
- Repetição com a mesma chave de idempotência é recusada.
- Corrigida asserção de contagem do ledger após a inclusão de `execution_started`.
- CI pendente.


### V12.13.6 — endurecimento de proveniência

- Rejeita IDs booleanos/ inválidos e digests malformados no relatório de verificação dos ZIPs.
- Adiciona testes para IDs e digests adulterados e confirma que os quatro relatórios são verificados individualmente por attestation.
- A CI do commit anterior permanece pendente; estes testes ainda dependem de execução para serem considerados validados.


### V12.13.6 — endurecimento estrutural adicional

- Rejeita caminhos ZIP com segmentos vazios ou `.`, nomes duplicados e cabeçalho Content-Length malformado.
- Valida SHA-40 do commit e os seis nomes exatos da matriz antes de baixar artifacts.
- Adiciona testes offline para caminhos, entradas duplicadas e Content-Length inválido.
- A execução ponta a ponta do workflow complementar para o commit 5a1f2d5 foi concluída com sucesso; a CI dos commits posteriores de hardening está em andamento.


### V12.13.6 — pré-validação sem efeitos de rede

- Valida integralmente os metadados dos seis artifacts e os nomes exatos da matriz antes de iniciar qualquer download.
- Adiciona testes garantindo que nomes inesperados e digests malformados são rejeitados sem criar arquivos nem iniciar downloads.
