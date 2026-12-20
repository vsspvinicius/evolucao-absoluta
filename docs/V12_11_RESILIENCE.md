# V12.11 — Resiliência após reinicialização (incremento inicial)

## Problema
O histórico SQLite e a chave de idempotência sobrevivem à recriação do runtime, mas o limite `max_calls` anterior era mantido apenas em memória. Reiniciar o processo restaurava capacidade de execução.

## Implementação inicial
- Novo `PersistentCallLimiter`, armazenado no mesmo arquivo SQLite da auditoria.
- Reservas transacionais com `BEGIN IMMEDIATE`, escopo por `adapter_id:action`.
- Reserva convertida em consumo persistente quando o gateway confirma `execution_started`.
- Reserva liberada apenas quando o gateway confirma que a execução não começou.
- Reserva aberta permanece consumindo capacidade após encerramento abrupto. É uma escolha fail-closed: disponibilidade pode ser sacrificada para não autorizar uma chamada adicional sem saber se a anterior começou.
- Testes de recriação do limitador/runtime, concorrência entre threads, liberação segura e morte abrupta de subprocesso.

## Critérios ainda pendentes
- Confirmar CI completa no HEAD desta etapa.
- Ampliar crash testing para cada fronteira do gateway: antes do dispatch, após `execution_started`, durante adaptador, após retorno e antes/depois da verificação.
- [x] Implementar claim transacional por operação, lease com expiração e fencing token monotônico; eventos de reconciliação verificam o token dentro da mesma transação que grava o evento.
- [ ] Verificar atomicidade de transições e recuperação com processos concorrentes separados; a cobertura atual de leases inclui expiração e rejeição de token obsoleto, mas ainda precisa de teste multi-processo.
- Criar procedimento auditável para investigar reservas órfãs; não remover automaticamente.
- Integrar verificadores de destino reais e testar persistência em Windows/macOS/Linux.
- Imposição de timeout por isolamento de processo permanece pendente.

## Limitações
- Quota é cumulativa por adaptador/ação; não é janela temporal nem rate limit do provedor.
- SQLite coordena processos que compartilham o mesmo arquivo e filesystem compatível; não é mecanismo distribuído para hosts diferentes ou armazenamento de rede.
- Reserva órfã pode bloquear capacidade até intervenção segura.
- A cadeia SQLite não é WORM e não autentica administrador.
- Nenhum crash test prova ausência de efeitos externos duplicados em todos os provedores; idempotência no destino continua necessária.

## Estado
Implementação e testes adicionados ao repositório; CI e validação comportamental aguardam confirmação. Manifesto continua em 12.5.0 e prompt padrão continua V11. Nenhuma release/tag final foi criada.


## V12.11.2 — Claims de reconciliação com fencing

- Cada `correlation_id` pode ter apenas um lease ativo no banco.
- `claim_reconciliation` usa `BEGIN IMMEDIATE` e emite fencing token monotônico por operação.
- Lease expirado pode ser assumido por outro worker com token maior.
- `append` valida owner, token e expiração dentro da mesma transação que grava eventos de reconciliação; um worker antigo não consegue gravar após perder o lease.
- O verificador de destino é chamado fora da transação para não manter lock SQLite durante I/O externo.
- O coordenador renova o lease antes de persistir a observação e sempre tenta liberar o claim.
- Testes cobrem exclusividade, expiração, fencing e rejeição de gravação sem claim.

### Limites remanescentes
- O lease usa relógio UTC/epoch do host; relógios divergentes entre máquinas não são suportados. O mecanismo destina-se a processos no mesmo host/arquivo SQLite.
- Se o verificador demorar mais que o lease, o worker perde o direito de registrar resultado; a observação deve ser repetida por um novo worker, sem reexecutar a ação original.
- SQLite em filesystem de rede ou entre hosts não é um coordenador distribuído suportado.
- Ainda falta teste de concorrência multi-processo em CI e crash testing em todas as fronteiras do gateway.


## V12.11.3 — Integridade das transições da auditoria

O ledger agora aplica validações de estado dentro da transação de append:
- `execution_started` exige `requested` prévio e não pode ser duplicado.
- `executed` e `execution_outcome_unknown` exigem início de execução.
- `executed` não pode ser registrado duas vezes.
- `verified` não pode encerrar uma operação já declarada como não executada.
- `reconciled_not_executed` exige operação iniciada e ainda não terminal.
- Eventos de reconciliação desconhecida/falha exigem operação ainda pendente.
- Eventos de reconciliação continuam sujeitos à validação do fencing token dentro da mesma transação.

Essas regras impedem transições contraditórias por meio da API normal do ledger. Não protegem contra administrador que altere diretamente o arquivo SQLite e reconstrua os hashes; a limitação de confiança do armazenamento permanece.
