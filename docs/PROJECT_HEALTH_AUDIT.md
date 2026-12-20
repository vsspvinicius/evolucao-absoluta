# Auditoria automática de saúde do repositório

## Objetivo

Consolidar sinais já produzidos pelos auditores de arquitetura e rastreabilidade, verificar referências de versão/prompt e destacar lacunas entre o inventário de testes e a matriz de capacidades. O relatório não cria uma nota global artificial.

## Execução local

~~~bash
python scripts/audit_project_health.py
python scripts/audit_project_health.py --output dist/repository-health.json
~~~

O comando retorna código diferente de zero somente quando encontra bloqueios objetivos nos auditores agregados ou inconsistências estruturais. Avisos de documentação e rastreabilidade permanecem revisáveis.

## Integração contínua

O workflow \`.github/workflows/validate.yml\` executa o relatório depois dos testes automatizados e da validação estática. Cada combinação de sistema operacional/Python publica \`repository-health.json\` junto do pacote portátil e checksum.

O relatório registra metadados do run e o ponto de captura. Isso demonstra que o passo de auditoria foi alcançado após o passo de testes naquele job; não substitui a inspeção do resultado de cada job, não certifica a matriz inteira e não valida o comportamento do agente.

## O que é verificado

- Resultado agregado da auditoria de rastreabilidade de capacidades.
- Resultado agregado da auditoria do grafo arquitetural.
- Existência do prompt padrão declarado no manifesto.
- Coerência básica entre versão/prompt do manifesto e README.
- Arquivos de teste sem referência na matriz de rastreabilidade.
- Capacidades sem mapeamento de casos comportamentais.
- Metadados de CI, quando fornecidos pelo ambiente.

## Interpretação dos estados

- \`CLEAN\`: nenhum bloqueio ou aviso foi encontrado pelos critérios implementados.
- \`REVIEW_REQUIRED\`: existem avisos que exigem revisão; não significa falha automática.
- \`BLOCKED\`: há erro estrutural objetivo ou auditoria componente bloqueada.

## Limitações

- Associação de um teste a uma capacidade não prova cobertura efetiva.
- Arquivo de teste não mapeado pode ser legítimo; a lista é um alerta, não uma falha.
- A captura CI é local ao job; para afirmar aprovação multiplataforma, todos os jobs da matriz precisam terminar com sucesso.
- Nenhum resultado deste relatório promove o prompt V12, comprova aprendizagem autônoma ou substitui avaliação comportamental independente.
- O manifesto permanece em 12.5.0 e o prompt padrão permanece V11 até decisão e validação separadas.


## Comparação histórica de relatórios

O utilitário \`scripts/compare_health_reports.py\` compara dois relatórios JSON previamente gerados:

~~~bash
python scripts/compare_health_reports.py baseline.json current.json
python scripts/compare_health_reports.py baseline.json current.json --output comparison.json
python scripts/compare_health_reports.py baseline.json current.json --fail-on-regression
~~~

A comparação identifica novos erros, avisos, arquivos de teste sem rastreabilidade, capacidades sem cenários mapeados e piora do estado global. Também lista itens resolvidos.

O modo padrão é informativo e retorna sucesso mesmo quando encontra regressões. Use \`--fail-on-regression\` para transformar regressões estruturadas em falha do comando. Isso permite adoção gradual, sem bloquear a CI por uma comparação cuja linha de base ainda não foi selecionada.

Para manter uma série histórica, preserve relatórios CI por commit e escolha explicitamente uma linha de base aprovada. Não compare relatórios de schemas ou critérios incompatíveis. O comparador não baixa nem autentica artifacts automaticamente.
