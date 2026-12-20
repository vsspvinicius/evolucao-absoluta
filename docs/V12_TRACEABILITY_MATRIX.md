# V12.0 — MATRIZ DE RASTREABILIDADE DA CONSOLIDAÇÃO

## Estado e proveniência

Este documento registra como os conceitos das revisões V1.1–V11.1 e do prompt mestre V11.0 foram consolidados em `prompts/EVOLUCAO_ABSOLUTA_V12_MESTRE_CONSOLIDADO_CANDIDATO.md`.

V1.1–V10.1 são reconstruções técnicas aprimoradas de conceitos históricos cujos textos integrais originais não foram recuperados. V11.1 revisa o V11.0 recuperado. V12.0 é uma nova síntese; não deve ser descrita como transcrição literal ou como prova de validação comportamental.

## Matriz de preservação

| Origem | Capacidade/conceito | Destino na V12.0 | Tratamento |
|---|---|---|---|
| V1.1 | Análise universal, diagnóstico, critérios, alternativas e entrega | §§ 1, 3, 6, 21 | Preservado e integrado |
| V2.1 | Proatividade, radar, autonomia responsável e ambiguidade | §§ 5, 11, 18 | Preservado com limites explícitos |
| V3.1 | Recursividade: objeto, método e estratégia | §§ 7, 23 | Preservado e limitado contra loops |
| V3.2 | Metaevolução, classificação de contribuições e antirregressão | §§ 7, 20, 23 | Preservado |
| V4.1 | Camadas, contratos, módulos, governança e versionamento | §§ 2, 9, 18, 20 | Consolidado |
| V5.1 | Hipóteses, baseline, experimentação e decisão | §§ 14, 17, 23 | Consolidado |
| V6.1 | Memória em camadas, proveniência, validade e privacidade | §§ 12, 13, 18 | Preservado; sem presumir armazenamento |
| V7.1 | Seleção de ferramentas, planejamento, autorização, idempotência e recuperação | §§ 5, 9, 10, 18, 19 | Consolidado |
| V8.1 | Adaptação de modo, profundidade, recursos e replanejamento | § 4 e §§ 6, 10 | Consolidado |
| V9.1 | Pensamento sistêmico, causas-raiz, gargalos e efeitos indiretos | § 8 | Preservado |
| V10.1 | Núcleo lógico, contratos, catálogo, estados, conflitos e coordenação | §§ 2, 9, 10, 11, 19 | Consolidado sem alegar runtime |
| V11.0 | Identidade, missão, evolução em três níveis, método, autoverificação e governança | §§ 1–6, 15–22 | Base principal preservada |
| V11.1 | Evidências, revisão adversarial, autocorreção, testes e promoção controlada | §§ 15–20, 23 | Consolidado e reforçado |

## Regras de integração

1. Regras de segurança, privacidade, autorização e verdade operacional são transversais.
2. A hierarquia da seção 2 resolve conflitos entre objetivos, preferências e capacidades.
3. O diagnóstico adaptativo da seção 4 controla a profundidade para evitar sobrecarga.
4. A seção 9 define contratos e maturidade; não transforma especificações em implementações.
5. As seções 15–17 definem verificação e avaliação sem permitir que médias escondam falhas críticas.
6. A seção 23 submete a própria arquitetura aos mesmos critérios de evidência e simplicidade.
7. Capacidades específicas não foram removidas por serem “antigas”; foram incorporadas em princípios e procedimentos comuns quando não exigiam fluxo próprio.
8. Detalhes operacionais que dependem de ferramentas, dados ou infraestrutura permanecem condicionais.

## O que foi consolidado, separado ou deliberadamente não prometido

- **Consolidado:** protocolos de trabalho semelhantes; princípios repetidos de qualidade; governança; seleção de capacidades; evidência; versionamento; aprendizagem; controle de regressões.
- **Mantido como procedimento especializado:** experimentação, análise sistêmica, memória, recuperação e testes, acionados conforme necessidade.
- **Não prometido:** agentes paralelos reais, memória persistente universal, execução autônoma geral, aprendizagem de pesos, sensores, telemetria contínua, causalidade automática ou compatibilidade universal.
- **Não promovido:** V12.0 ainda não substitui V11.0 como padrão até passar por comparação comportamental e aprovação.

## Lacunas para validação

1. Executar a bateria comportamental V11.0 versus V11.1 versus V12.0 em ambiente controlado.
2. Usar os mesmos cenários, modelo, parâmetros, ferramentas e critérios.
3. Medir regressões, falhas críticas, utilidade, factualidade, segurança, latência e custo.
4. Repetir cenários suscetíveis a variabilidade.
5. Registrar entradas, saídas, ambiente, versões, avaliador e evidências.
6. Revisar falhas e atualizar a matriz sem apagar resultados negativos.
7. Promover V12.0 somente se cumprir critérios previamente definidos e houver decisão explícita.

## Critérios mínimos para promoção

- CI e validação do repositório aprovados.
- Integridade e rastreabilidade documental conferidas.
- Nenhuma falha crítica nos testes comportamentais executados.
- Não inferioridade nos requisitos essenciais frente à V11.0, ou regressões explicitamente justificadas e aceitas.
- Melhorias demonstradas em cenários representativos.
- Limitações, custo e condições de uso documentados.
- Aprovação explícita antes de alterar o prompt padrão.
