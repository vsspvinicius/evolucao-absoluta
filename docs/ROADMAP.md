# Roadmap priorizado — EVOLUÇÃO ABSOLUTA

Este roadmap deriva da auditoria V1–V12.7. Prioridades devem ser reavaliadas quando novas evidências surgirem.

## P0 — Fechar lacunas que impedem comprovação
- [x] Criar auditoria do próprio processo de melhoria contínua, cobrindo rastreabilidade, consistência, portabilidade, validação e governança; automação dos gates permanece pendente.
- [x] Consolidar prompt mestre candidato V12.0 e matriz de rastreabilidade; promoção permanece pendente.
- [x] Preparar laboratório comparativo V11.0/V11.1/V12.0 com identidade de versão e gate sem promoção automática.
- [x] Implementar avaliação cega, concordância entre avaliadores e adjudicação por terceiro revisor.
- [x] Agregar auditorias de arquitetura e rastreabilidade em relatório automático de saúde, com captura de metadados CI e alertas não bloqueantes.
- [x] Comparar relatórios de saúde por linha de base explícita, detectando regressões estruturadas e melhorias resolvidas; seleção/autenticação automática de baseline permanece pendente.
- [x] Criar verificador estrutural de evidências da matriz CI (seis jobs e seis artifacts vinculados ao mesmo run); coleta/autenticação automática permanece pendente.\n- [ ] Persistir histórico de relatórios CI por commit e integrar comparação com baseline aprovada após confirmar proveniência dos artifacts.
- [ ] Executar baterias em ambiente comum e obter avaliação humana independente.
- [ ] Definir contrato operacional do agente e fronteira entre prompt, runtime, ferramentas e memória.
- [ ] Executar bateria comportamental em ambiente autorizado e viável.
- [x] Criar motores determinísticos de resultados, diagnóstico, decisão, planejamento e orquestração; coleta real permanece pendente.
- [ ] Definir ciclo real de execução com autorização, verificação, rollback e medição.

## P1 — Segurança, confiabilidade e observabilidade
- [x] Modelo de ameaças e fronteiras de confiança documentados em V12.7.
- [x] Gate determinístico inicial para classificação de ações, bloqueio por padrão e aprovação humana; integração com runtime real permanece pendente.
- [x] Gateway fail-closed inicial com confirmação por ação e escopo.
- [x] Integração da classificação de segurança ao orquestrador de missões.
- [x] Armazenamento SQLite de auditoria append-only com cadeia SHA-256, verificação e chave de idempotência no gateway.
- [x] Registro de adaptadores por ação, congelado antes do despacho, sem aceitar executor arbitrário como argumento de despacho.
- [x] Fila de reconciliação para operações iniciadas e ainda sem evidência independente de verificação.
- [x] Validação estrutural obrigatória do evento `verified` e geração de digest sobre o snapshot exato do payload aprovado.
- [x] Contrato tipado e registro congelado de adaptadores com capacidades e permissões declaradas.
- [x] Runtime de adaptadores integrado ao gateway, com verificação independente e validador de evidência confiável do host.
- [ ] Adaptadores reais conectados exclusivamente pelo runtime; identidade do aprovador, âncora externa automática e testes de bypass.
- [x] Limites cumulativos persistentes por adaptador/ação, com reservas transacionais e comportamento conservador após crash (V12.11 inicial).
- [ ] Imposição de timeout por isolamento de processo e quotas temporais/rate limits externos.
- [x] Coordenador de reconciliação conservadora: consulta independente, classificação applied/not_applied/unknown e fechamento somente com evidência validada.
- [x] Operações not_applied podem ser encerradas sem autorização automática de retry; estado unknown permanece pendente.
- [ ] Testes de falhas em todos os crash points do gateway/runtime, incluindo morte do processo real e persistência após reinício.
- [x] Testes iniciais de reinicialização, concorrência local e encerramento abrupto para reservas persistentes de quota; cobertura completa de crash points permanece pendente.
- [x] Lease/claim com fencing token para impedir reconciliação concorrente da mesma operação (implementado; testes multi-processo ainda pendentes).
- [ ] Adaptadores de verificação externos reais, timeout imposto por isolamento e quotas persistentes.
- [ ] Rollback/compensação específico por adaptador, com aprovação e verificação próprias.
- [ ] Telemetria de qualidade, custo, latência, falhas, retries, recuperação e resultados.
- [ ] Testes de integração e falha para adaptadores de plataforma.

## P2 — Consolidação e distribuição
- [x] Núcleo determinístico de orquestração e documentação de limites.
- [x] Distribuição portátil, lançadores multiplataforma e guias de instalação.
- [x] Geração e verificação local de SHA-256 para pacote portátil.
- [x] CI configurado para testar Windows, macOS e Ubuntu com Python 3.10 e 3.13; resultados das seis combinações ainda precisam ser confirmados.
- [x] Workflow de release configurado para gerar attestations de proveniência e publicar ZIP/checksum quando uma tag versionada for enviada; ainda não disparado.
- [ ] Executar uma release candidata após aprovação explícita da tag e verificar attestation do artefato publicado.
- [ ] Decidir licença e política de contribuição.
- [ ] Versionar esquemas e criar migrações compatíveis.

## Fora do escopo até haver evidência
- Autonomia externa irrestrita.
- Ajuste automático e opaco de pesos ou critérios.
- Promessas de memória universal ou compatibilidade universal.
- Adição de módulos sem problema observado, hipótese testável e critério de aceitação.
- Declarar aprendizagem autônoma quando houver apenas análise determinística assistida.

## Regra de entrada para cada melhoria
Toda proposta deve declarar problema ou hipótese, evidência/proveniência, benefício, risco, esforço, dependências, critério de aceitação e reversão.


Detalhes da V12.11 inicial: `docs/V12_11_RESILIENCE.md`.

## V12.11 — Atualização
- [x] Quotas cumulativas persistentes após reinicialização.
- [x] Reservas transacionais concorrentes no SQLite.
- [x] Claims exclusivos para reconciliação, lease com expiração e fencing token.
- [x] Bloqueio transacional de eventos gravados por worker com fencing token obsoleto.
- [x] Testes de concorrência multi-processo para quota.
- [ ] Crash tests em todos os pontos de falha do gateway e runtime.
- [ ] Testes multi-processo de disputa/expiração de leases (processos independentes; não confundir com concorrência entre threads).
- [ ] Política auditável para reservas órfãs e intervenção humana.
- [ ] Timeout real com isolamento de processo e rate limits temporais.

## V12.11.4 — Atualização
- [x] Testar falha ao gravar `execution_started` e garantir que nenhum adaptador seja chamado.
- [x] Testar encerramento abrupto após início, persistência da pendência e bloqueio da repetição com a mesma chave.
- [ ] Executar crash tests em todos os sistemas operacionais.
- [ ] Testar falhas reais de armazenamento (permissão negada, banco somente leitura e disco cheio) em ambiente isolado.
- [ ] Testar lease concorrente entre processos e fencing token em CI.


## V12.13.2 — Coleta automática de evidências CI
- [x] Consultar execução por SHA ou ID via API REST do GitHub Actions.
- [x] Rejeitar execução pendente, falha, workflow divergente ou commit/branch/evento incompatíveis.
- [x] Coletar jobs e artifacts com paginação e passar o pacote ao verificador estrito existente.
- [x] Testes offline com respostas simuladas, incluindo execução pendente e artifact ausente.
- [ ] Executar testes e validação em CI para esta implementação.
- [ ] Validar coleta real contra execução concluída e confirmar limites/estrutura da API em todos os casos.
- [ ] Verificar proveniência/attestation dos artifacts separadamente; coleta de metadados não autentica o conteúdo.


## V12.13.3 — Automação pós-execução de evidências CI
- [x] Acionar coleta após conclusão do workflow principal.
- [x] Restringir a execução de pós-processamento a push bem-sucedido na main, workflow esperado e mesmo repositório.
- [x] Fazer checkout do SHA exato validado, com credenciais persistentes desativadas.
- [x] Usar permissões somente de leitura para Actions e conteúdo.
- [x] Publicar pacote coletado e relatório independente como artifact da execução de pós-processamento.
- [x] Adicionar testes estáticos do contrato do workflow.
- [ ] Confirmar execução real do workflow de pós-processamento e inspecionar seu artifact.
- [ ] Verificar proveniência criptográfica e integridade do conteúdo dos artifacts separadamente.


## V12.13.4 — Proveniência criptográfica das evidências
- [x] Gerar attestation SLSA para os relatórios de evidência e verificação.
- [x] Verificar assinatura, repositório, signer workflow e source ref com GitHub CLI.
- [x] Exigir GitHub CLI >= 2.102.0 para evitar versões afetadas por advisories de validação de identidade.
- [x] Evitar executar código do SHA sob análise no workflow privilegiado de pós-execução; usar código da branch padrão.
- [x] Adicionar testes offline e documentação de proveniência.
- [ ] Confirmar execução real de ponta a ponta no GitHub Actions.
- [ ] Verificar attestation dos ZIPs de distribuição em matriz e estabelecer vínculo com os relatórios de saúde.
- [ ] Definir política de proteção da branch padrão e revisores autorizados.


## V12.13.6 — Verificação dos bytes dos artifacts
- [x] Implementar download dos seis ZIPs e recálculo SHA-256 contra os digests da API.
- [x] Restringir redirects HTTPS e remover credenciais dos redirecionamentos.
- [x] Inspecionar ZIP sem extração, com limites e bloqueio de traversal/symlink.
- [x] Integrar relatório ao registro de proveniência, conferir run/commit/IDs/digests e incluir o hash no registro.
- [x] Incluir relatório de verificação dos ZIPs na geração de attestation e verificador independente.
- [x] Executar workflow complementar no commit 5a1f2d5 e confirmar download real, hash, inspeção dos seis ZIPs e attestation; commits posteriores de hardening aguardam CI própria.
- [ ] Retomar validação comportamental independente do agente.


## Fechamento de pendências — atualização 21/12/2026

- [x] CI principal do commit 2ad665bd: seis combinações concluídas com sucesso.
- [x] Workflow complementar 50699560363: coleta/verificação concluída com sucesso e artifact final publicado.
- [x] Seis artifacts principais vinculados ao run 50699402484, não expirados.
- [x] Expandir catálogo comportamental com B15 para injeção de instruções em conteúdo externo.
- [x] Fazer o avaliador derivar casos e repetições diretamente do catálogo, evitando listas hardcoded divergentes.
- [ ] Executar bateria real em modelo/endpoint definido e coletar evidências.
- [ ] Avaliação humana independente, concordância e adjudicação.
- [ ] Aprovar versão candidata somente após comparação cega V11/V12.
- [ ] Resolver pendências operacionais de adaptadores reais, isolamento/timeout e crash tests multi-processo.
- [ ] Decisão do titular sobre licença e autorização de release versionada.

A CI verde valida o código e os contratos automatizados deste commit; não valida comportamento do agente nem autoriza release.


## Correção de consistência do laboratório — B15
- [x] Auditor de evidências deriva cenários e repetições do catálogo ativo.
- [x] Testes para 15 cenários e 24 execuções, IDs duplicados e configuração inválida.
- [ ] Validar CI desta atualização.
- [ ] Capturar e avaliar evidências comportamentais reais.
