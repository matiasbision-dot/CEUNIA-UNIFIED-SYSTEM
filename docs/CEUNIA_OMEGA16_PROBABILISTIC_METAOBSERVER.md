# CEUNIA Ω16: Metaobservador probabilístico de patrones y transferencia contextual

## Propósito

Ω16 identifica patrones recurrentes en observaciones y simulaciones, estima probabilidades descriptivas y evalúa si un patrón podría ser relevante en un contexto diferente. La unidad de aprendizaje no es un hecho aislado: son regularidades respaldadas por múltiples observaciones.

## Flujo

1. Recibir observaciones estructuradas con identificador, contexto, rasgos del patrón, resultado y procedencia.
2. Agrupar recurrencias por patrón y canal de evidencia.
3. Exigir soporte mínimo de dos casos.
4. Estimar una probabilidad posterior Beta(1,1): (éxitos + 1) / (casos + 2).
5. Informar intervalo Wilson del 95% como resumen de incertidumbre frecuentista.
6. Medir similitud contextual mediante Jaccard sobre pares clave=valor.
7. Marcar candidatos de transferencia para validación, sin convertirlos en reglas universales.

## Separación epistemológica

- `observed`: resultados observados en el mundo o proceso real.
- `simulated`: resultados generados por simulación bajo supuestos explícitos.

Los canales nunca se suman entre sí. Una simulación no aumenta el soporte empírico observado. Las probabilidades dependen de la muestra, del diseño y de los supuestos; no representan certezas ni causalidad.

## Límites y gobernanza

- La similitud Jaccard es una heurística transparente, no una distancia semántica aprendida.
- El mínimo de dos recurrencias evita tratar un caso único como patrón, pero no constituye validación estadística suficiente.
- La transferencia es una hipótesis que debe validarse en el contexto destino.
- No hay actualización autónoma de modelos, políticas, permisos o autonomía.
- El módulo no ejecuta acciones ni autoriza decisiones.
- Los datos de entrada deben minimizar información personal y secretos.

## Pruebas

Se incluyen pruebas unitarias para separación de evidencia, soporte mínimo, transferencia contextual, IDs duplicados, validación de procedencia e intervalos acotados. La existencia de estas pruebas no implica que hayan sido ejecutadas por CI.

## Autoría y trazabilidad

CEUNIA — Néstor Matías de la Peña. Ω16 es una propuesta de módulo determinista y de solo lectura dentro de la evolución experimental de CEUNIA.


## Nota de interpretación
El estimador Beta(1,1) y el intervalo Wilson son resúmenes descriptivos condicionados por la muestra. La transferencia usa la similitud Jaccard máxima entre contextos de soporte y el destino; es una heurística potencialmente optimista, no una distancia semántica aprendida. El mínimo de dos observaciones no constituye validación estadística suficiente. Evidencia observada y simulada permanecen en canales separados.
