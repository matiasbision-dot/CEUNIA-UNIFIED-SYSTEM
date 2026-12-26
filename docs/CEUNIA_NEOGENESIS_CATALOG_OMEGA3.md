# CEUNIA Ω³ — Catálogo de referencia y adopción neogenética

**Estado:** iteración de catálogo versionado, pendiente de CI/revisión.  
**Persistencia:** mismo ledger Ω12 y Memoria Viva; sin base paralela.

## Ciclo de vida del candidato

La detección no modifica el conocimiento aprobado. El ciclo queda separado:

1. **Observed:** registro de una interacción con procedencia y evidencia.
2. **Candidate:** patrón recurrente que supera los umbrales exploratorios.
3. **Approved:** un revisor registra una decisión explícita en Memoria Viva.
4. **Adopted:** una operación separada incorpora el patrón a una nueva versión del catálogo.
5. **Quarantined / deprecated:** estados de revisión que no permiten adopción.

Aprobar un candidato no lo incorpora automáticamente al catálogo. Adoptarlo tampoco ejecuta acciones externas.

## Catálogo versionado

Cada adopción crea un registro de tipo `fact` en LivingMemory con:

- Esquema `CEUNIA_NEOGENESIS_REFERENCE_CATALOG_V1`.
- Número de versión y versión anterior.
- Conjunto completo de claves de patrón reconocidas.
- Patrón incorporado en esa versión.
- Identificador del candidato aprobado.
- Fecha, justificación y referencias de evidencia.
- Estado inicial observado, seguido de aprobación registrada en LivingMemory.

Las versiones anteriores se conservan. El arranque del motor carga el catálogo aprobado de mayor versión y combina sus claves con las referencias históricas configuradas explícitamente.

## Operación

1. Registrar el candidato mediante el motor.
2. Revisar el candidato con `review_candidate(..., decision="approve")`.
3. Adoptarlo explícitamente mediante `adopt_candidate(...)`.
4. Verificar la versión y la genealogía con `list_reference_catalog()` y `verify_integrity()`.

La adopción es idempotente por patrón: repetir la misma operación no crea una nueva versión ni duplica el evento de catálogo.

## Gobernanza y límites

- El revisor y la justificación quedan registrados en Memoria Viva.
- Esta capa todavía recibe el identificador del revisor como dato declarado; no verifica credenciales, roles ni firma criptográfica del revisor.
- No implementa revocación de consentimiento ni una autoridad de consentimiento.
- Una clave de patrón es seudónima, no anónima.
- El catálogo amplía el espacio de patrones reconocidos; no demuestra causalidad, beneficio ni una capacidad general.
- La adopción registra conocimiento de referencia; no concede permisos de ejecución.

La autenticación de revisores, la revocación, el solapamiento parcial de relaciones, el puente con el runtime MVP y la gobernanza multi-proceso permanecen en el alcance P0 del issue #337.
