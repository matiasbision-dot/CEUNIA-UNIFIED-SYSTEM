# MetaPotercia v2 — Auditoría de ejecución y protocolo corregido v1.1

**Fecha:** 2026-12-10  
**Estado:** aclaración metodológica versionada; no reemplaza ni borra el protocolo v1.0 ni sus resultados.  
**Evidencia:** benchmark sintético, sin validación externa.

## 1. Hallazgos de auditoría sobre v1.0

### 1.1 Ventanas declaradas que no separaban etapas reales

El código v1.0 declaraba `TRAIN_END=360` y `VALIDATION_END=520`, pero esos valores no gobernaban operaciones distintas de entrenamiento o validación. La implementación ejecutaba adaptación online prequential: predice, congela la decisión, revela el objetivo y actualiza historiales. No había selección de hiperparámetros en un bloque de validación.

La versión 1.1 describe el procedimiento como es: warm-up inicial de 24 observaciones; adaptación online causal antes del inicio OOS; evaluación OOS en índices [520,720), con actualización causal después de cada predicción. No se usa OOS para elegir pesos, umbrales ni parámetros. Esto es evaluación prequential online, no un test estático sin actualización.

### 1.2 Semillas de desarrollo declaradas pero no ejecutadas por el benchmark

La constante `DEVELOPMENT_SEEDS=1000..1015` se reportaba como metadata, pero `run_benchmark` ejecutaba las semillas confirmatorias 2000..2099. No se deben mostrar las semillas de desarrollo como si hubieran sido ejecutadas por el benchmark. La v1.1 las elimina del reporte principal. Las pruebas unitarias siguen utilizando semillas pequeñas explícitas para comprobar determinismo y equivalencia.

### 1.3 Nombre incorrecto del agregado

El campo `development_pooled_primary` agregaba las primeras tres familias usando las semillas confirmatorias, no semillas de desarrollo. La v1.1 lo renombra `confirmatory_pooled_primary`. La familia delayed-coupling se mantiene como transferencia estructural reservada y se informa separadamente.

### 1.4 Coste de ejecución redundante

Las cinco ramas recalculaban por separado la misma serie, las mismas siete predicciones candidatas y los mismos historiales de error. Esos historiales son independientes de la elección de cada brazo: todos reciben las mismas predicciones candidatas y el mismo objetivo revelado. La selección de un brazo no cambia la historia de error de las siete candidatas.

La v1.1 calcula una sola trayectoria causal compartida por familia/semilla y evalúa las cinco reglas de selección sobre el mismo estado. Se conserva `run_seed` como referencia independiente y se agrega una prueba de regresión que exige igualdad exacta de todos los campos entre ejecución compartida e independiente para la misma familia, semilla y los cinco brazos.

## 2. Cambios versionados en v1.1

- Protocolo de reporte: `cross-generator-v1.1`.
- Reporte ya no declara semillas de desarrollo que no ejecuta.
- `development_pooled_primary` pasa a `confirmatory_pooled_primary`.
- El esquema temporal se describe como adaptación online prequential y OOS [520,720), no como train/validation estáticos.
- Se añade `execution_mode` para documentar el cálculo compartido de historiales.
- El benchmark agrupa las cinco ramas en una trayectoria común.
- Test de equivalencia exacta: `run_seed_all_arms == [run_seed(..., arm) for arm in ARMS]`.

## 3. Invariantes que no deben cambiar

La optimización solo comparte cálculos idénticos. Deben permanecer iguales:
- generadores, ecuaciones y semillas;
- candidatos, pesos, ventanas y reglas de puntuación;
- orden causal de predicción → congelar → revelar objetivo → actualizar;
- 100 semillas confirmatorias por familia;
- 4 familias, 5 brazos y 200 objetivos OOS por ejecución;
- contrastes, intervalos, reglas de decisión y holdout delayed-coupling.

No se reduce el tamaño de muestra ni se omiten familias para conseguir una ejecución más rápida.

## 4. Interpretación

La equivalencia exacta entre la ejecución agrupada y la ejecución independiente valida que la optimización no altera los resultados por brazo. El tiempo de ejecución debe comprobarse en CI. Un CI exitoso y un hash reproducible acreditan comportamiento de software y determinismo, no eficacia fuera de estos generadores sintéticos.

La familia delayed-coupling sigue siendo una transferencia sintética estructural, no validación en datos del mundo real.
