## [12.5.0] — Distribuição verificável

- O construtor portátil agora gera um manifesto lateral SHA-256 para cada ZIP.
- Adicionado verificador independente que detecta corrupção, alteração do pacote e divergência do nome esperado.
- CI verifica o checksum antes de publicar ZIP e manifesto como artifacts.
- Adicionados testes para geração, conferência e detecção de adulteração do checksum.
- V11.0 continua como prompt padrão; a validação comportamental do agente permanece pendente.
- SHA-256 não autentica a origem quando ZIP e manifesto vêm da mesma origem comprometida; attestations e releases permanentes permanecem como próximos passos.

null