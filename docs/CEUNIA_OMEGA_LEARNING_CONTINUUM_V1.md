# CEUNIA Ω Learning Continuum v1.2 · domain adapters

## Adaptadores de evidencia

### PACR v0.4
`adapt_pacr_v04(report, observed_at=...)` comprueba SHA-256, secuencia de semillas y cadenas de ledger; normaliza log-loss por semilla para el modelo online y cada brazo adaptativo. Dominio: clasificación binaria con deriva conceptual; unidad: nats; alcance: sintético.

### Potercia v2
`adapt_potercia_v2_reports(reports, observed_at=...)` valida hashes, protocolo, cortes temporales, brazos, orden y no solapamiento de semillas. Puede reunir bloques disjuntos 0–31 y 32–63 solo cuando los protocolos coinciden. Normaliza MAE y MSE por brazo, manteniendo cohortes emparejadas.

### Learning Ω EXP-001
`adapt_meta_learning_exp001(report, observed_at=...)` comprueba el hash, conjunto de semillas y coherencia entre resultados por semilla y resumen. Conserva por separado TEST y TRANSFER, con familias de tarea y cohortes diferentes. No permite que una mejora en TEST oculte una transferencia desfavorable.

## Reglas comunes
- Los adaptadores verifican estructura, integridad declarada y compatibilidad; no autentican por sí mismos la fuente original.
- Los promedios son descriptivos. Los intervalos, correcciones múltiples y conclusiones inferenciales permanecen en los informes originales.
- PACR, Potercia y metaaprendizaje conservan dominios, métricas y unidades diferentes. No se crea una puntuación global.
- Evidencia sintética reproducible se mantiene como `SYNTHETIC_ONLY`; no autoriza promoción.
- `observed_at` debe proceder del proceso que importa el artefacto y llevar zona horaria.

## Pruebas
Las pruebas cubren integridad SHA-256, coherencia por semilla, cohortes emparejadas, agregación de bloques disjuntos, rechazo de semillas solapadas y separación TEST/TRANSFER.


## Current integration status — 19-12-2026

The local Learning Continuum, NEOGÉNESIS event chain and temporal/offline bridge are present on current `main` through PR #218. Family-specific PACR, Potercia, Meta-Learning and replay import adapters are a separate layer. This document describes their target contract; the code and tests are recovered in a separate integration PR and still require current CI validation. No historical metric is promoted merely by importing its record.
