# CEUNIA Ω11 — Meta-MAA Ω2: auditoría prequential de pronósticos

**Estado:** extensión experimental propuesta en PR Draft. Solo memoria local acotada y datos sintéticos. No conectado a entorno real. No valida desempeño real ni autoriza piloto.

## Objetivo

Cerrar el ciclo de aprendizaje observacional sin introducir adaptación opaca: cada pronóstico se registra antes de conocer el resultado; luego se liquida con la observación posterior y se compara con una referencia simple. La versión actual mide el desempeño, pero no modifica automáticamente el predictor.

## Protocolo temporal

1. **Emitir:** registrar identificador, instante de emisión, pronóstico Meta-MAA y pronóstico de referencia.
2. **Esperar:** el resultado todavía no participa de ninguna métrica.
3. **Liquidar:** incorporar el valor observado únicamente cuando su marca temporal sea posterior a la emisión.
4. **Evaluar:** calcular errores del pronóstico y de la referencia.
5. **Resumir:** informar métricas descriptivas sobre una ventana acotada de resultados liquidados.

Se rechazan identificadores duplicados dentro del conjunto pendiente y del historial retenido, fechas sin zona horaria, valores negativos/no finitos, emisiones fuera de orden, liquidaciones anteriores a la emisión y liquidaciones fuera de orden.

## Métricas

- **MAE:** media del error absoluto del pronóstico.
- **Sesgo medio:** media del error firmado (observado menos pronosticado). Positivo indica subestimación sistemática.
- **MAE de referencia:** error absoluto medio de la predicción ingenua suministrada por el evaluador (por ejemplo, último valor observado).
- **Skill frente a referencia:** 1 − MAE_modelo / MAE_referencia. Positivo indica menor MAE que la referencia en la ventana; negativo, mayor. Si el MAE de referencia es cero, el skill queda indefinido.

Estas métricas son descriptivas y dependientes de la secuencia evaluada. No constituyen prueba estadística, calibración probabilística ni evidencia de generalización.

## Límites de aprendizaje y autonomía

Ω2 **evalúa, no se autoentrena**. No cambia coeficientes, umbrales, ventanas, prompts ni modelos a partir de los resultados. La comparación permite decidir posteriormente, con validación independiente, si conviene estudiar una actualización controlada.

No ejecuta acciones, no modifica permisos ni autonomía, no incorpora datos personales y no activa el piloto. La retención en memoria del proceso es acotada; no constituye almacenamiento persistente ni registro de auditoría externo.

## Validación

La demostración usa una serie sintética determinista y compara mediana móvil contra último valor observado. La ejecución CI debe informar estado sintético y no podrá presentarse como validación de predicción en producción.

Antes de cualquier evaluación real: definir fuente y frecuencia de telemetría, referencia congelada, horizonte de pronóstico, ventanas de evaluación, tratamiento de datos faltantes, política de retención, criterios de parada y análisis independiente.

**Estado Ω11: NO INICIAR.** Sin conexión real, datos humanos ni autorización de piloto.
