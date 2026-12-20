# Runtime de adaptadores — V12.10

## Fluxo
`AdapterRuntime` é o ponto de entrada do host para operações declaradas:
1. valida ação, operação e tipo de entrada;
2. resolve o adaptador no registro de capacidades congelado;
3. verifica permissões e limite de chamadas;
4. cria um registro de ferramentas interno e congelado;
5. encaminha a operação pelo `tool_gateway.dispatch()`;
6. para ações externas/sensíveis, mantém a exigência de aprovação explícita do gateway;
7. após retorno do adaptador, chama `verify()` para consulta independente;
8. exige `evidence_validator` confiável do host, que deve verificar existência, conteúdo e SHA-256 real da evidência;
9. só então registra o evento `verified`.

## Recuperação e incerteza
- Falha do executor: o gateway registra `execution_outcome_unknown`; a operação não é repetida.
- Retorno sem validador: runtime responde `RECONCILIATION_REQUIRED`.
- Falha na verificação: registra `verification_failed`, mantém a operação pendente e não repete.
- Chave de idempotência repetida: gateway recusa novo despacho.
- Limite de chamadas: aplicado pelo runtime no processo atual.

## Confiança e limites
O runtime não expõe referências de adaptadores no pedido; o host controla registro, permissões, aprovação e validador de evidência. Ainda assim, trata-se de uma fronteira lógica dentro do mesmo processo Python, não de sandbox. Um código privilegiado pode contorná-la. O validador de evidência é código confiável do host e deve confirmar o artefato de forma independente; o runtime não consegue inferir a veracidade da evidência só pelos metadados.

O campo timeout ainda é declarativo: não existe isolamento/terminação garantida de execução nesta etapa. O limite de chamadas é local ao processo e reinicia quando o runtime é recriado; não substitui quotas persistentes do serviço de destino. A fila de auditoria permite identificar pendências, mas a retomada exige consulta do estado externo. Nenhuma operação incerta é repetida automaticamente.

## Escopo
Os testes usam adaptadores simulados e banco SQLite temporário. Não foi conectado serviço externo real, nem realizada transação, envio, publicação ou alteração de dados.


## Limites persistentes — V12.11 inicial

O runtime usa `PersistentCallLimiter` no mesmo banco SQLite da auditoria. O limite declarado por adaptador/ação é reservado de forma transacional antes do despacho e permanece após recriar o runtime.

- Despacho que não chegou a `execution_started`: a reserva é liberada.
- Despacho que iniciou execução: a reserva é convertida em consumo persistente.
- Processo encerrado abruptamente com reserva em aberto: a reserva continua ocupando capacidade. Isso é deliberadamente conservador; não há liberação automática porque não é possível provar que o efeito externo não começou.
- Duas instâncias disputando a mesma quota usam `BEGIN IMMEDIATE`; a capacidade não pode ser excedida pela concorrência local ao mesmo arquivo SQLite.

A quota é um limite cumulativo persistido por `adapter_id:action`, não uma taxa por minuto e não substitui rate limiting do serviço externo. Reservas órfãs podem reduzir disponibilidade e exigem reconciliação administrativa segura; não devem ser removidas automaticamente.
