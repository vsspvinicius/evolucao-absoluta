# Contrato de adaptadores — V12.10

## Objetivo
Definir uma fronteira explícita entre o runtime confiável e adaptadores de ferramentas. Cada adaptador declara sua identidade, ações/operações, tipos de entrada, risco, permissões, reversibilidade, timeout, idempotência, limite de chamadas, rollback e método/tipo de evidência.

## Interface mínima
- `execute(context)`: realiza somente a operação declarada.
- `verify(context, execution_result)`: consulta o destino independentemente e devolve `VerificationEvidence`.
- A verificação não pode simplesmente repetir ou confiar no retorno de `execute`.
- Evidência contém referência, SHA-256, método, verificador e estado observado.

## Registro de capacidades
`AdapterContractRegistry`:
1. aceita descritores validados e adaptadores que implementam as duas funções;
2. rejeita ações duplicadas;
3. exige congelamento antes de resolver capacidades;
4. nega ação, operação, tipo de entrada ou permissão não declarados;
5. não oferece mutação do registro após congelamento.

## Limites desta entrega
Esta etapa implementa o contrato e a validação de capacidades, não a integração com o gateway nem execução de ferramentas reais. O registro não é sandbox, não autentica permissões do sistema operacional, não impõe timeout por si só e não impede que código privilegiado no mesmo processo chame adaptadores diretamente. O campo de timeout e os limites declarados ainda precisam ser impostos por um executor/runtime confiável. A verificação real e a validação do hash do artefato serão conectadas em etapas seguintes.

## Política de recuperação
Uma operação com resultado incerto nunca deve ser repetida automaticamente. Primeiro deve ser consultado o estado externo por `verify()`. Somente evidência independente validada pelo runtime pode permitir registrar `verified`. Se o destino não oferecer consulta confiável, a operação permanece pendente e exige reconciliação humana.
