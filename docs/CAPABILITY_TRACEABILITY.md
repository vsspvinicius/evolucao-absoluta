# Matriz de rastreabilidade histórica — V1 a V11

**Versão do projeto:** V11.5.0  
**Natureza:** rastreabilidade documental inicial, sujeita a revisão por fontes primárias.

## Objetivo
Conectar princípios históricos às capacidades atuais, requisitos, artefatos, testes e lacunas. A matriz evita que a evolução apague capacidades anteriores e impede que documentação seja confundida com validação comportamental.

## Estados
- `specified`: requisito descrito.
- `implemented`: artefato funcional presente.
- `unit_tested`: código auxiliar coberto por testes unitários.
- `behavior_pending`: comportamento real do agente ainda não demonstrado.
- `partially_traced`: associação histórica inferida a partir de resumos ou documentos; exige confirmação por fonte primária quando possível.

## Cobertura atual
A matriz cobre as 12 capacidades CAP-001 a CAP-012 do inventário arquitetural. Cada capacidade aponta para versões históricas, princípios, requisitos atuais, artefatos, cenários de teste, critérios de aceitação e lacunas.

Consulte o arquivo estruturado [capability_traceability.json](../architecture/capability_traceability.json) para os registros completos.

## Limitações históricas
1. O repositório não contém os textos integrais de todas as versões iniciais.
2. O prompt original integral V10 não foi recuperado; a reconstrução técnica permanece identificada como não literal.
3. Portanto, o vínculo entre versões antigas e capacidades atuais é uma rastreabilidade inicial, não prova de equivalência textual ou preservação perfeita.

## Regra de integridade
A presença de um artefato ou teste unitário não valida automaticamente o comportamento do agente. A bateria comportamental real permanece pendente. Nenhuma capacidade pode receber estado `validated` sem evidência adequada e critérios previamente definidos.

## Revisão futura
Quando documentos primários antigos forem recuperados, revisar os vínculos, registrar a fonte e atualizar o nível de confiança. Não preencher lacunas com reconstruções apresentadas como fatos.
