# Recuperação e reconciliação — V12.10

## Princípio
O coordenador de recuperação consulta o destino externo, mas nunca executa novamente uma operação. A decisão de repetir uma operação é um novo ato de execução, com nova autorização e nova chave, fora do processo de reconciliação.

## Estados observados
- `applied`: exige `VerificationEvidence` e validação independente pelo host; então registra `verified`.
- `not_applied`: registra `reconciled_not_executed` e encerra a pendência, mas não autoriza retry.
- `unknown`: registra observação inconclusiva e mantém a operação pendente.
- exceção, evidência inválida ou estado malformado: registra falha e mantém pendência.
- ledger comprometido: bloqueia a reconciliação antes de consultar qualquer destino.

## Contrato do verificador
`destination_verifier(correlation_id, metadata)` deve consultar o estado real do destino, não inferir a partir do retorno do adaptador ou do ledger local. Retorna um mapeamento com `state` e, para `applied`, evidência estruturada. O validador confiável deve confirmar a referência, conteúdo e SHA-256 real.

## Recuperação após crash
Se o processo morrer após `execution_started`, a próxima inicialização pode chamar `RecoveryCoordinator.reconcile()`. O coordenador lê operações pendentes e consulta o destino. Não é seguro deduzir que a operação não ocorreu só porque falta evento `executed`.

## Limitações
- Não há adaptador de destino real incluído nesta etapa.
- O verificador e o validador são componentes confiáveis fornecidos pelo host.
- `not_applied` não cria nova execução; a decisão de tentar novamente exige autorização separada e nova chave de idempotência.
- Não há rollback/compensação automática: só deve existir quando um adaptador específico implementar e verificar esse fluxo, com aprovação própria.
- O banco SQLite não é WORM e ainda requer âncora externa para resistência a administrador.

## Controle de concorrência V12.11.2

A reconciliação agora exige claim exclusivo no SQLite por `correlation_id`. O claim tem expiração e fencing token monotônico. Os eventos `verified` reconciliados, `reconciled_not_executed`, `reconciliation_unknown` e `reconciliation_failed` exigem claim atual; a validade do owner, token e prazo é verificada dentro da mesma transação que grava o evento.

O verificador externo é chamado fora da transação. Se ultrapassar o lease, o worker perde o direito de registrar a observação. O worker seguinte pode consultar novamente o destino, mas nunca reexecuta a operação original.
