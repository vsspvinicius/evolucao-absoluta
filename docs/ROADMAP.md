# Roadmap priorizado — EVOLUÇÃO ABSOLUTA

Este roadmap deriva da auditoria V1–V12.5.0. Prioridades devem ser reavaliadas quando novas evidências surgirem.

## P0 — Fechar lacunas que impedem comprovação
- [x] Consolidar prompt mestre candidato V12.0 e matriz de rastreabilidade; promoção permanece pendente.
- [x] Preparar laboratório comparativo V11.0/V11.1/V12.0 com identidade de versão e gate sem promoção automática.
- [x] Implementar avaliação cega, concordância entre avaliadores e adjudicação por terceiro revisor.
- [ ] Executar baterias em ambiente comum e obter avaliação humana independente.
- [ ] Definir contrato operacional do agente e fronteira entre prompt, runtime, ferramentas e memória.
- [ ] Executar bateria comportamental em ambiente autorizado e viável.
- [x] Criar motores determinísticos de resultados, diagnóstico, decisão, planejamento e orquestração; coleta real permanece pendente.
- [ ] Definir ciclo real de execução com autorização, verificação, rollback e medição.

## P1 — Segurança, confiabilidade e observabilidade
- [ ] Threat model incluindo prompt injection, exfiltração, abuso de ferramentas, credenciais e cadeia de dependências.
- [ ] Matriz de permissões por ferramenta/ação, privilégio mínimo e política de confirmação.
- [ ] Telemetria de qualidade, custo, latência, falhas, retries, recuperação e resultados.
- [ ] Testes de integração e falha para adaptadores de plataforma.

## P2 — Consolidação e distribuição
- [x] Núcleo determinístico de orquestração e documentação de limites.
- [x] Distribuição portátil, lançadores multiplataforma e guias de instalação.
- [x] Geração e verificação local de SHA-256 do pacote portátil.
- [x] CI gera, verifica e publica ZIP e checksum como artifacts temporários.
- [ ] Criar releases versionadas e permanentes com assets e checksums.
- [ ] Gerar e verificar attestations de proveniência para releases.
- [ ] Testar instalação em Windows, macOS e Linux.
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
