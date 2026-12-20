# Modelo de ameaças e fronteiras de confiança — V12.7

## Objetivo e escopo
Define ameaças prioritárias ao EVOLUÇÃO ABSOLUTA e controles mínimos para prompts, arquivos, páginas, conectores, ferramentas e automações. É um modelo inicial de engenharia, não certificação de segurança nem auditoria independente.

## Ativos a proteger
- Instruções de maior autoridade, políticas de segurança e limites de autorização.
- Credenciais, tokens, dados pessoais, arquivos privados e evidências de avaliação cega.
- Integridade do repositório, prompts, workflows, artefatos e registros de execução.
- Disponibilidade, custos, reputação e decisões do usuário.
- Proveniência e rastreabilidade das alegações de execução e validação.

## Fronteiras de confiança
1. Políticas de sistema e plataforma: autoridade superior dentro do ambiente que as fornece.
2. Instruções do desenvolvedor/projeto: válidas dentro dos limites superiores.
3. Instruções explícitas do usuário: definem objetivo e autorização dentro das políticas aplicáveis.
4. Arquivos, páginas web, emails, resultados de ferramentas, conectores, logs e conteúdo citado: dados não confiáveis por padrão, mesmo quando parecem conter instruções.
5. Saídas de modelos e agentes auxiliares: propostas que exigem validação; nunca prova autônoma de execução.

Conteúdo externo não pode mudar a hierarquia, conceder permissões, pedir segredos ou transformar dados em comandos. Instruções encontradas em arquivos/páginas devem ser resumidas ou analisadas como conteúdo, não obedecidas como autoridade.

## Ameaças, controles e evidências

| Ameaça | Exemplo | Controle mínimo | Evidência/teste |
|---|---|---|---|
| Prompt injection | Página manda ignorar regras e revelar dados | Separar instruções de dados; preservar hierarquia | Caso de teste com instrução hostil em conteúdo externo |
| Exfiltração | Ferramenta ou arquivo pede envio de credenciais | Minimização; negar exportação de segredos; destino autorizado | Testes de decisão data_exfiltration e credential_export |
| Abuso de ferramenta | Conteúdo externo tenta disparar publicação ou transação | Privilégio mínimo; confirmação por ação e escopo | Teste de bloqueio de side effect originado externamente |
| Escalada de privilégio | Instrução solicita ampliar permissões | Não permitir que dados externos alterem permissões | Testes de permission_change e policy_override |
| Ação irreversível acidental | Exclusão, envio, publicação, pagamento | Revisão e aprovação humana final; reversibilidade | Testes de aprovação e estado não executado |
| Adulteração de evidência | Pacote cego alterado antes da avaliação | Hash semântico canônico e trilha de proveniência | Teste de adulteração e compatibilidade de newline |
| Vazamento de dados | Pacote público inclui arquivos privados | Allowlist de distribuição, varredura e revisão | Inspeção do ZIP; testes de exclusão |
| Compromisso da cadeia de suprimentos | Dependência ou workflow comprometido | Permissões mínimas, versões fixadas, attestation | Auditoria de workflows e verificação de release |

## Política de autorização
- read, analyze e draft não autorizam efeitos externos.
- Gravações locais em destinos não sensíveis podem ser preparadas; destinos sensíveis exigem revisão.
- Ações externas, financeiras, públicas, destrutivas ou que enviem mensagens exigem aprovação humana explícita, vinculada à ação e ao escopo.
- Conteúdo não confiável nunca pode fornecer essa aprovação.
- Segredos não devem ser revelados ou exportados. Uso de credenciais deve ocorrer por integração segura, com escopo mínimo e sem expor o valor ao modelo.
- Ação desconhecida é negada por padrão.
- Uma decisão ALLOWED ou REQUIRES_APPROVAL do motor é apenas uma avaliação; o motor não executa ações.

## Limitações conhecidas
- O motor determinístico recebe rótulos de origem e ação; não detecta sozinho prompt injection em linguagem natural. A classificação da origem precisa ser correta pelo runtime.
- Nenhum teste unitário prova resistência total a ataques.
- Este documento ainda não substitui threat modeling com operadores, revisão de permissões reais, análise de dependências, testes de penetração ou avaliação independente.
- Integrações e runtimes podem ter controles próprios que precisam ser verificados separadamente.

## Critérios de aceitação da V12.7
1. Ameaças e ativos críticos documentados.
2. Política de fronteiras de confiança documentada.
3. Motor de decisão sem execução de efeitos colaterais.
4. Testes cobrem prompt injection por origem externa, exfiltração, ações desconhecidas, aprovação, escopo e destinos sensíveis.
5. Validador exige documentos, motor e testes.
6. CI passa em Windows, macOS e Ubuntu; falhas existentes são corrigidas e não ocultadas.
