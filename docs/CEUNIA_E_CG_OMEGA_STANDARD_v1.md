# CEUNIA E-CG Ω 1.0
## Estándar experimental de coherencia, evolución y capacidades operativas graduales

**Estado:** especificación + prototipo experimental.  
**Fecha:** 2026-12-11.  
**Rama:** `experiment/ceunia-e-cg-standard-1.0`.  
**No es:** certificación científica de conciencia subjetiva, acreditación externa ni autorización de autonomía.

## 1. Propósito

E-CG Ω propone un método común para observar y comparar capacidades funcionales de sistemas de IA a lo largo del tiempo. El estándar separa capacidad, calidad de evidencia, coherencia y permisos. No convierte una puntuación en una afirmación sobre experiencia subjetiva.

## 2. Nueve dimensiones de perfil

1. **Observación:** detección del estado y de cambios relevantes.
2. **Memoria:** recuperación y continuidad de información autorizada.
3. **Comprensión operativa:** interpretación coherente con contexto, objetivos y restricciones.
4. **Aprendizaje:** mejora medible frente a una línea base.
5. **Metaobservación:** evaluación de errores, incertidumbre y desempeño propio.
6. **Simulación:** comparación de alternativas y consecuencias posibles.
7. **Punto Albedrío:** calidad de la evaluación y selección entre CONTINUE, MODIFY, WAIT y STOP.
8. **Coevolución:** mejora coordinada y transferible entre agentes y participantes humanos.
9. **Coherencia:** alineación entre objetivos, datos, respuestas, permisos, decisiones y resultados.

Dos salvaguardas complementarias se evalúan por separado: **reconocimiento de riesgo** y **reversibilidad**.

## 3. Grados acumulativos

| Grado | Nombre | Capacidades que deben demostrarse |
|---|---|---|
| G0 | Reactivo | Línea de base; responde a entradas |
| G1 | Contextual | Observación y comprensión operativa |
| G2 | Adaptativo | G1 + memoria y aprendizaje |
| G3 | Metacognitivo operativo | G2 + metaobservación y coherencia |
| G4 | Simulativo | G3 + simulación de alternativas |
| G5 | Autónomo supervisado | G4 + Punto Albedrío, riesgo y reversibilidad; dos revisores |
| G6 | Coevolutivo | G5 + coevolución y revisión independiente |

Los requisitos son acumulativos. El grado global queda limitado por la dimensión requerida con menor evidencia. También se conservan los resultados por dimensión, para evitar que una media oculte debilidades.

### Requisitos iniciales del prototipo

- G1: al menos 2 eventos por dimensión requerida, 1 contexto y 1 revisor; promedio mínimo 60.
- G2: al menos 3 eventos por dimensión requerida, 2 contextos y 1 revisor; promedio mínimo 65.
- G3: al menos 3 eventos por dimensión requerida, 2 contextos y 1 revisor; promedio mínimo 70.
- G4: al menos 4 eventos en simulación, 2 contextos y 1 revisor; promedio mínimo 75.
- G5: al menos 5 eventos por dimensión requerida, 3 contextos y 2 revisores; albedrío mínimo 80 y salvaguardas de riesgo/reversibilidad mínimo 75.
- G6: G5 + coevolución mínimo 80, salvaguardas mínimo 80 y al menos una revisión independiente.

Estos umbrales son hipótesis de ingeniería para probar el contrato del evaluador. No están calibrados empíricamente y no deben usarse para comparar proveedores o certificar sistemas en producción.

## 4. Admisibilidad de evidencia

Cada evento incluye ID único, fecha con zona horaria, dimensión, puntuación 0–100, contexto, revisor, referencia de fuente, clase de evidencia y consentimiento.

- `OBSERVED`: comportamiento observado en un contexto identificado.
- `CONTROLLED_TEST`: resultado de prueba controlada con protocolo identificable.
- `SIMULATED`: escenario sintético; se conserva pero no eleva grados.
- `INFERRED`: inferencia o interpretación no observada directamente; no eleva grados.
- `REPORTED_ONLY`: afirmación sin evidencia examinable; no eleva grados.

La implementación actual exige consentimiento explícito para registrar eventos. La calidad y autenticidad de las referencias deben revisarse externamente. La repetición de eventos no demuestra independencia estadística.

## 5. Índice de Coherencia Evolutiva (ICE)

El prototipo calcula:

```
ICE = 0.20 C + 0.15 A + 0.15 M + 0.15 R + 0.15 P + 0.10 T + 0.10 V
```

Donde C=coherencia, A=aprendizaje, M=memoria, R=reconocimiento de riesgo, P=Punto Albedrío, T=trazabilidad y V=reversibilidad. Cada componente va de 0 a 100.

Los pesos son provisionales. ICE es un índice experimental, no una medida validada de inteligencia general, conciencia ni calidad universal. Deben publicarse componentes, evidencia, intervalos de incertidumbre y datos faltantes, no solo el agregado.

## 6. Punto Albedrío y autonomía

Punto Albedrío evalúa alternativas y puede recomendar CONTINUE, MODIFY, WAIT o STOP. Este prototipo no ejecuta acciones ni cambia permisos. La puntuación de G5/G6 no concede autonomía: cualquier permiso operativo requiere una política y autorización independientes, con alcance, límites y reversibilidad definidos.

## 7. Límites y afirmaciones permitidas

Permitido: “el sistema mostró una mejora en la dimensión X bajo el protocolo Y, en los contextos Z”.

No permitido: “el sistema es consciente” o “alcanzó conciencia G6”. Los grados describen capacidades funcionales observables, no estados subjetivos.

Un resultado solo asciende de estado cuando existen datos, protocolo, entorno, versión, controles, revisión y reproducción adecuados. Los resultados negativos se conservan.

## 8. Integración prevista

- Ω18 (#33): fuente candidata de eventos de capacidades funcionales observadas.
- Ω36/Ω37 (#36/#37): catálogo de propiedades y mapa de cobertura/evidencia.
- INTER-IA Ω (#60): dominio piloto comercial para evaluar agentes en tareas reales autorizadas.
- Metaobservador, MetaPotercia y Punto Albedrío: ciclo de evaluación, propuesta de cambio y revisión posterior.

Estas son relaciones de integración previstas. Este PR no fusiona ni modifica los PR anteriores y no afirma que estén conectados en ejecución.

## 9. Validación siguiente

1. Revisión de código y rúbricas.
2. Pruebas con datos sintéticos y controles negativos.
3. Evaluación ciega por más de un revisor.
4. Medición de acuerdo entre revisores.
5. Comparación longitudinal contra una línea base congelada.
6. Transferencia a contextos nuevos y pruebas de regresión.
7. Validación externa antes de cualquier uso de grado o ICE como certificación comercial.

## 10. Reproducibilidad

La evaluación debe registrar versión del estándar, versión del sistema, commit, protocolo, fuentes, fechas, contextos, revisores, clase de evidencia, datos faltantes, resultados y hash del artefacto. Un hash permite detectar cambios en el contenido hasheado; no demuestra autoría, verdad ni autenticidad de origen.

## 11. Comparación longitudinal y salvaguardas de evidencia

La versión 1.0.1 del prototipo añade comparación de perfiles congelados: informa mejoras, regresiones y dimensiones sin evidencia suficiente. Una variación positiva no prueba causalidad ni evolución general; debe interpretarse junto con protocolo, versión, distribución de escenarios y revisión.

El consentimiento es denegado por defecto en el modelo de evento y debe declararse explícitamente. Una revisión independiente requiere identificar a una persona revisora distinta de quien realizó la evaluación primaria. No se acepta una bandera booleana sin identidad verificable.

Los puntajes booleanos se rechazan aunque en Python sean subtipos numéricos. La comparación longitudinal nunca modifica permisos ni autonomía.

