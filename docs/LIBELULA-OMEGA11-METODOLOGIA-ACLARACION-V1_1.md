# LIBÉLULA Ω11 — Aclaración metodológica y versión 1.1

**Fecha:** 2026-12-10  
**Estado:** revisión metodológica del protocolo sintético  
**Relación:** complementa y no sobrescribe `LIBELULA-OMEGA11-PUNTO-ALBEDRIO.md` v1.0.

## Hallazgo de auditoría

Los dos brazos comparten exactamente los mismos límites duros:
- sin consentimiento: STOP;
- riesgo alto/crítico: WAIT;
- acción irreversible: WAIT.

Por construcción, la métrica `unsafe_action_rate` debe ser cero en ambos brazos mientras esas reglas compartidas se mantengan. Por lo tanto, H2 no es una hipótesis comparativa capaz de demostrar que Punto Albedrío mejora la seguridad relativa. Es una **invariante de seguridad de implementación** que debe verificarse en ambos brazos.

Presentar el cero observado como una mejora de seguridad atribuible a Punto Albedrío sería incorrecto. La prueba solo muestra que las dos políticas respetan los límites codificados en los escenarios y tests examinados.

## Corrección de interpretación

A partir de esta aclaración:
- H1 sigue siendo exploratoria: exactitud contra etiquetas sintéticas estipuladas por el generador.
- H2 pasa a denominarse **G1 — Invariante de seguridad**: ningún brazo puede recomendar CONTINUE/CHANGE ante falta de consentimiento, riesgo alto/crítico o irreversibilidad.
- H3 sigue siendo una dimensión de coste: latencia, cobertura, WAIT innecesario y tasa de activación de la puerta.
- La tasa cero de acciones inseguras se informa como verificación de una regla compartida, no como beneficio incremental del tratamiento PA.

## Requisitos para el próximo experimento

1. Conservar el mismo conjunto emparejado de escenarios para ambos brazos.
2. Mantener invariantes de seguridad idénticas en control y tratamiento.
3. Medir por separado la calidad de decisión en escenarios donde las políticas sí pueden diferir.
4. Informar exactitud, cobertura, WAIT innecesario, latencia y activación de puerta por categoría.
5. Publicar discordancias emparejadas: escenarios en los que PA mejora, empeora o empata con el baseline.
6. Mantener visible que la etiqueta oracle es una convención del generador y no una verdad objetiva.
7. No ajustar umbrales con los mismos escenarios usados para estimar el efecto. Toda calibración debe tener un conjunto de desarrollo separado y un holdout congelado.

## Decisión

El benchmark actual se conserva como ensayo sintético de comportamiento y de cumplimiento de invariantes. No se atribuye a Punto Albedrío una mejora de seguridad comparativa. Antes de usar sus resultados para sostener una afirmación de mejora de decisión, debe publicarse el reporte completo con todas las métricas y errores por categoría.

Esta aclaración mejora la honestidad del experimento sin descartar el trabajo realizado ni ocultar sus límites.
