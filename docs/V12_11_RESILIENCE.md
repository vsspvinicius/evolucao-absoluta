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
- Implementar lease/claim com fencing token para impedir duas reconciliações simultâneas do mesmo correlation_id.
- Verificar atomicidade de transições e recuperação com processos concorrentes separados, não apenas threads.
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
