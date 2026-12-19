# Auditoria de proveniência de execução (V11.1.1)

## Objetivo
Verificar se os hashes do prompt e do catálogo declarados no arquivo de resultados correspondem aos arquivos fornecidos para auditoria, e se cada evidência individual contém metadados compatíveis com o ambiente e o commit declarado.

A partir da V11.1.1, novas capturas registram em cada evidência: versão do prompt, hash do prompt, caminho e hash do catálogo, commit declarado, modelo, versão do modelo, plataforma e timestamp de captura.

## Uso
Na raiz do repositório:

```powershell
python scripts/audit_run_provenance.py behavioral-results.json --prompt prompts/EVOLUCAO_ABSOLUTA_V11.md --catalog tests/BEHAVIORAL_TEST_CASES.json --evidence-dir behavioral-evidence
```

Para comparar o commit declarado com o HEAD local:

```powershell
python scripts/audit_run_provenance.py behavioral-results.json --verify-git
```

O modo `--verify-git` exige que o commit declarado seja igual ao HEAD atual do repositório. Se o resultado foi capturado em outro commit, faça a auditoria em um checkout daquele commit; não altere o campo apenas para obter CLEAN.

## O que é verificado
- SHA-256 atual do prompt e catálogo versus hashes registrados no ambiente.
- Coerência entre `commit_under_test`, ambiente e configuração de retomada.
- Unicidade dos pares caso/execução.
- Existência, confinamento de caminho e SHA-256 das evidências.
- Correspondência dos campos case_id, run, prompt/catalog hashes, commit, modelo e plataforma.
- Presença de resposta textual e timestamp de captura.

## Limites
- Um commit informado por parâmetro é uma declaração do operador. Sem `--verify-git`, ele não é comparado ao repositório local.
- O modo Git confirma apenas o HEAD do checkout atual; não prova que um processo externo realmente usou aquele checkout.
- Hashes comprovam correspondência dos bytes, não a qualidade, autoria ou veracidade da resposta.
- Evidências geradas antes da V11.1.1 não terão todos os metadados. Preserve-as como histórico; não as edite para simular proveniência. Para obter registros completos, execute uma nova bateria.
- A auditoria não modifica resultados ou evidências e não executa o modelo.
