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
