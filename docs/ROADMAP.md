# Roadmap priorizado — EVOLUÇÃO ABSOLUTA

Este roadmap deriva da auditoria integral V1–V11.4.0. Prioridades são orientativas e devem ser reavaliadas quando novas evidências surgirem.

## P0 — Fechar lacunas que impedem comprovação
- [x] Consolidar prompt mestre candidato V12.0 e matriz de rastreabilidade; promoção permanece pendente.
- [x] Preparar laboratório comparativo V11.0/V11.1/V12.0 com identidade de versão, comparação sob ambiente controlado e gate sem promoção automática.
- [x] Implementar pacote cego, chave privada separada e abertura pós-pontuação para avaliação independente.
- [ ] Executar as três baterias em ambiente comum e obter avaliação humana independente.
- [x] Implementar métricas cegas de concordância entre avaliadores e relatório de divergências.
- [x] Implementar adjudicação cega por terceiro revisor com preservação das avaliações originais.
- [ ] Conduzir avaliação independente real, adjudicar divergências e revisar confiabilidade das notas.
- [x] Criar matriz inicial de rastreabilidade V1–V11 para as 12 capacidades: princípio, requisito, artefato, teste e estado de evidência. A revisão por fontes primárias históricas permanece aberta.
- [x] Auditar referências cruzadas entre capacidades, artefatos, cenários e testes unitários; auditoria semântica e revisão por fontes primárias continuam abertas.
- [ ] Definir contrato operacional do agente e fronteira entre prompt, runtime, ferramentas e memória.
- [ ] Executar a bateria comportamental em ambiente autorizado e viável; não exigir execução local completa no equipamento de recursos limitados.
- [x] Criar motor determinístico para registrar e comparar resultados previstos/observados, baseline e proveniência; a coleta e medição de resultados reais permanece pendente.
- [ ] Definir ciclo de execução com autorização, verificação, rollback e medição.

## P1 — Segurança, confiabilidade e observabilidade
- [ ] Threat model incluindo prompt injection, exfiltração, abuso de ferramentas, credenciais e cadeia de dependências.
- [ ] Matriz de permissões por ferramenta/ação, privilégio mínimo e política de confirmação.
- [ ] Telemetria de qualidade, custo, latência, falhas, retries, recuperação e resultados.
- [ ] Revisão da confiabilidade das avaliações e concordância entre avaliadores.
- [ ] Testes de integração e de falha para cada adaptador de plataforma.

## P2 — Consolidação e distribuição
- [x] Criar núcleo de orquestração com relatório unificado e etapas explícitas; interface interativa, runtime geral e persistência transacional permanecem pendentes.
- [x] Criar distribuição portátil, lançadores multiplataforma, comandos unificados e guia de instalação.
- [ ] Versionar esquemas e criar migrações compatíveis.
- [ ] Releases assinadas ou processo verificável de publicação; âncoras externas quando justificadas.
- [ ] Decidir licença e política de contribuição.
- [ ] Documentar matriz de compatibilidade por plataforma/modelo.

## Fora do escopo até haver evidência
- Autonomia externa irrestrita.
- Ajuste automático e opaco de pesos ou critérios.
- Promessas de memória universal ou compatibilidade universal.
- Adição de módulos sem problema observado, hipótese testável e critério de aceitação.
- Declarar aprendizagem autônoma quando houver apenas análise determinística assistida.

## Regra de entrada para cada nova melhoria
Uma proposta só entra na fila de implementação quando tiver: problema observado ou hipótese claramente marcada; evidência/proveniência; benefício esperado; risco; esforço; dependências; critério de aceitação; plano de reversão; e justificativa de por que não é redundante.
