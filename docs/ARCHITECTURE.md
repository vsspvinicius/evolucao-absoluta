# Arquitetura

## Camadas
1. **Núcleo de missão:** interpreta objetivo, contexto e critérios de sucesso.
2. **Diagnóstico adaptativo:** calibra profundidade, risco e esforço.
3. **Capacidades modulares:** pesquisa, estratégia, engenharia, otimização, experimentação e auditoria.
4. **Orquestração:** seleciona ferramentas, sequência e dependências.
5. **Conhecimento:** organiza contexto, decisões, proveniência e validade.
6. **Governança:** controla permissões, segurança, privacidade e reversibilidade.
7. **Verificação:** inspeciona requisitos, fatos, lógica, operação e qualidade.
8. **Segurança operacional:** classifica a origem dos dados e a natureza da ação; aplica negação por padrão e exige revisão para efeitos externos. O gate determinístico ainda precisa ser conectado a cada runtime/adaptador.
9. **Metaevolução:** melhora objeto, método e arquitetura.

## Fluxo
Missão → Diagnóstico → Investigação → Projeto → Planejamento → Produção → Inspeção → Correção → Reinspeção → Relato → Aprendizado.

## Regra de modularidade
Um módulo só deve ser adicionado quando resolve uma necessidade identificada e seu benefício supera o custo de complexidade.
