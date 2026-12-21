# CEUNIA Memoria Viva + Aprendizaje Recursivo Ω v1.0

**Estado:** implementación experimental local, append-only por contrato, con aprendizaje de política de ranking condicionado a etiquetas humanas.  
**No es:** entrenamiento autónomo de pesos de un modelo fundacional, sincronización en tiempo real, ni aprendizaje con datos sin procedencia.

## Principio

La memoria no solo acumula registros: preserva episodios que pueden volver a alimentar el aprendizaje. El sistema observa el grafo, observa cómo lo observó y registra límites, sesgos de selección y estado del observador.

## Capas

1. **Memoria episódica:** snapshot, ciclo, timestamp, hash y propuestas.
2. **Metaobservación:** qué se clasificó, con qué método, qué quedó fuera y qué limitaciones tuvo el observador.
3. **Feedback explícito:** una persona revisa propuestas y registra `useful`, `not_useful` o `unknown`, con identificador de revisor y fecha.
4. **Aprendizaje recursivo:** un actualizador pairwise determinista ajusta pesos acotados del ranking cuando existe un mínimo de evidencia etiquetada.
5. **Auditoría:** versión de política, cantidad de ejemplos, hash y resultado de cada actualización.

## Entrenamiento y límites

El módulo actual sí implementa aprendizaje de una política de ranking pequeña, transparente y reproducible. No modifica pesos de LLM, no autoetiqueta, no aprende de feedback ambiguo y no cambia el grafo. Exige suficientes ejemplos útiles y no útiles. Los pesos permanecen entre 0 y 1 y se normalizan.

La política aprendida es una capa de priorización, no una verdad ni una probabilidad de éxito. Para entrenar modelos mayores se requerirán dataset governance, partición temporal train/validation/test, evaluación contra baseline, prevención de leakage, rollback y aprobación humana.

## Flujo de evolución

`Snapshot → Temporal Cycle → Meta-observation → Human Feedback → Policy Update → Evaluation → New Policy Version`

La observación recursiva explicita el efecto de selección: el motor solo puede evaluar candidatos generados desde el snapshot disponible. Los eventos externos no registrados, la evidencia ausente y el contexto humano omitido deben quedar visibles como límites.

## Próximas puertas

- Persistir ciclos, episodios y versiones de política en almacenamiento durable.
- Añadir comparador temporal out-of-sample y métricas de ranking/calibración.
- Vincular feedback a identidades verificadas y permisos.
- Conectar con CER como registro de eventos append-only, una vez reconciliado su contrato real.
- Habilitar actualización en tiempo casi real solo con colas idempotentes, control de concurrencia, monitoreo y rollback.

Hasta entonces, el ciclo es ejecutable por lotes sobre snapshots, no un servicio always-on.
