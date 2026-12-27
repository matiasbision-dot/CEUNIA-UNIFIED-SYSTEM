# CEUNIA Ω8 — Auditoría sintética de calidad de confirmación

**Estado:** experimento sintético reproducible; no calibrado con datos reales ni evidencia de operación.
**Propósito:** comparar tres reglas de confirmación ante escenarios estables, picos aislados, deriva persistente, deriva transitoria y recuperación.

## Diseño

- 20 semillas deterministas por escenario.
- 60 observaciones sintéticas por escenario.
- Ventanas de referencia y recientes de cinco observaciones.
- Tres reglas: dos señales consecutivas, separación temporal y ventanas no solapadas.
- Métricas: tasa de confirmación, falsa confirmación, demora de detección y costo de espera.

## Límites metodológicos

Las observaciones se generan artificialmente y el umbral es exploratorio. La etiqueta de verdad depende del escenario simulado, no de un diagnóstico externo. Las ventanas móviles solapadas generan dependencia entre señales; la regla de separación temporal no demuestra independencia estadística ni causal. Los resultados no deben trasladarse a sistemas productivos sin calibración, datos apropiados, análisis de sensibilidad y evaluación independiente.

El experimento no ejecuta acciones, no actualiza modelos, no cambia permisos ni aumenta autonomía. Sus resultados son una prueba del pipeline analítico, no evidencia de eficacia real.
