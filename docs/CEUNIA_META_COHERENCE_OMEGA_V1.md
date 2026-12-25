# META-COHERENCIA Ω v1.0
## Especificación funcional y contrato de evaluación

**Fecha de corte:** 24 de diciembre de 2026  
**Estado:** implementación inicial determinista; pendiente de revisión y CI de esta rama.  
**Módulo:** `core/meta_coherence.py`  
**Pruebas:** `tests/test_meta_coherence.py`

## 1. Propósito

META-COHERENCIA Ω evalúa la correspondencia trazable entre intención, atención, acción autorizada, resultado observado y trayectoria. La atención y la intención se regulan bidireccionalmente: la intención define criterios de observación; la evidencia observada puede confirmar o justificar una revisión de intención.

La coherencia es dinámica. Mantener una intención inicial no es requisito; una revisión justificada por evidencia puede ser más coherente que persistir en un objetivo obsoleto.

## 2. Modelo

`Intención → Atención → Observación → Evidencia → Metaobservación → Revisión de intención`

`Intención + Atención → Simulación → Punto Albedrío → Autorización → Acción → Resultado → Aprendizaje`

El circuito es recurrente. La trayectoria conserva el orden lógico declarado y las versiones de intención. El registro CER debe aportar la procedencia y la integridad del evento; el kernel no certifica por sí mismo tiempo externo, identidad, verdad o autoría.

## 3. Dimensiones separadas

| Dimensión | Medidas descriptivas |
|---|---|
| Atención–intención | Cobertura de criterios de intención con observaciones respaldadas por referencia de evidencia; relevancia media de las observaciones respaldadas. |
| Intención–acción | Acciones, ejecuciones y ejecuciones declaradas como autorizadas; referencias a observaciones atendidas. |
| Acción–resultado | Cobertura de resultados registrados para acciones ejecutadas y resultados con referencias de evidencia. |
| Trayectoria | Eventos ordenados, revisiones de intención, secuencia y continuidad de versiones. |
| Metaevaluación | Identidad/versionado del método, revisor y fecha declarada de evaluación. |
| Metaevaluación | Identidad/versionado del método, revisor y fecha declarada de evaluación. |

No se calcula un score global. Un promedio podría ocultar una ejecución no autorizada, evidencia ausente o una revisión de intención sin fundamento.

## 4. Contrato de entrada

- `assessment_id`: identificador de evaluación.
- `method`: `method_id`, `method_version`, `reviewer_id` y `created_at` para que el método de evaluación también sea auditable.
- `method`: `method_id`, `method_version`, `reviewer_id` y `created_at` para que el método de evaluación también sea auditable.
- `intent`: `intent_id`, versión positiva, propósito y criterios `criterion_id/description`.
- `attention[]`: `observation_id`, `criterion_id`, `intent_version`, relevancia entre 0 y 1, `observed` y `evidence_ref`.
- `actions[]`: `action_id`, versión de intención, `attention_refs[]`, estado PROPOSED/AUTHORIZED/EXECUTED/ABSTAINED y booleano `authorized`.
- `outcomes[]`: `action_id`, estado OBSERVED/UNKNOWN/NOT_OBSERVED y `evidence_refs[]`.
- `trajectory[]`: `event_id`, secuencia entera creciente, tipo de evento y versión de intención. INTENT_REVISED exige motivo y evidencia.

Las referencias son identificadores de fuentes administradas por el sistema llamador. No se descargan ni verifican automáticamente.

## 5. Reglas fail-closed y hallazgos

- Los identificadores duplicados, descripciones vacías, tipos inválidos, relevancia no finita o fuera de rango, fechas sin zona horaria y estados desconocidos se rechazan.
- Los criterios sin observación respaldada quedan como no atendidos.
- Una observación sin referencia no aumenta la cobertura basada en evidencia.
- Una acción ejecutada sin autorización declarada genera UNAUTHORIZED_EXECUTION; el kernel no bloquea ni revierte acciones externas.
- Una acción ejecutada sin resultado queda pendiente, no se presume exitosa.
- Un resultado OBSERVED sin evidencia no se promueve como resultado respaldado.
- Una revisión de intención requiere motivo y evidencia; las versiones no pueden retroceder.
- Una trayectoria ausente, sin evento inicial de intención o con secuencia no monótona requiere revisión. Una evaluación sin criterios tampoco puede declararse estructuralmente coherente.

## 6. Salida y límites epistemológicos

La salida contiene dimensiones, coberturas, conteos y hallazgos. `score` permanece null; `success_inferred`, `subjective_consciousness_inferred` y `authorization_granted` permanecen false.

`STRUCTURALLY_COHERENT` significa solamente que no se dispararon las reglas implementadas con la entrada recibida. No demuestra que la intención sea buena, que la atención haya capturado todo el entorno, que la acción haya sido correcta, que el resultado sea exitoso o que exista conciencia subjetiva.

## 7. Integración CEUNIA

- **Metaobservador:** identifica desalineaciones y solicita revisión.
- **Memoria Viva:** conserva episodios, versiones y correcciones revisables.
- **Simulación:** compara alternativas antes de PA.
- **Riesgo:** agrega evaluación de consecuencias e incertidumbre sin esconderlas en el score.
- **Punto Albedrío:** delibera CONTINUE/RECALIBRATE/WAIT/ABSTAIN; no concede permisos.
- **INTER-IA:** aporta observaciones de múltiples agentes conservando actor, versión y procedencia.
- **CER:** registra la trayectoria y referencias; el hash protege integridad del contenido registrado, no su verdad.
- **ONECLICK:** puede invocar la evaluación, pero toda operación externa mantiene su autorización independiente.

## 8. Validación pendiente

Esta versión añade pruebas unitarias deterministas para cobertura, autorización, evidencia, revisiones, resultados pendientes, valores no finitos, orden de trayectoria e identificadores duplicados. La ejecución de CI en el PR y la revisión independiente aún son necesarias. No hay conexión a proveedores, base de datos productiva, cliente real ni validación externa.
