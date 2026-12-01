# CEUNIA Ω11 — Memo de decisiones metodológicas para revisión

**Versión:** 0.1  
**Estado:** recomendación técnica no aprobada. No sustituye revisión estadística independiente, ética, legal ni de privacidad.  
**Alcance:** ordenar decisiones pendientes para que el responsable del estudio pueda aprobarlas explícitamente antes del prerregistro.

## 1. Qué está resuelto y qué no

La documentación define una tarea candidata acotada (resumen y clasificación de textos públicos no sensibles), tres condiciones humanas (HUMAN_ONLY, HUMAN_AI, HUMAN_AI_ENVIRONMENT) y AI_ONLY como referencia separada. También define cinco dimensiones de calidad D1–D5.

No están resueltos: diseño final, resultado primario, contraste primario, regla de puntuación entre evaluadores, parámetros para tamaño muestral, materiales y aprobaciones institucionales.

## 2. Recomendación provisional de diseño

**Preferencia para revisión: diseño entre sujetos con asignación aleatoria a los tres brazos humanos**, si la población y los recursos permiten reclutamiento suficiente.

Motivos:
- reduce transferencia de estrategias y aprendizaje entre condiciones;
- evita que la misma persona compare herramientas o procedimientos y lleve experiencia de un brazo al siguiente;
- simplifica la interpretación de la condición asignada.

Coste: requiere más participantes que un diseño intra-sujeto y no elimina diferencias individuales. El análisis deberá contemplar participante y tarea/material; la decisión final depende de viabilidad y del cálculo de precisión/potencia.

AI_ONLY se mantiene como referencia de sistema en materiales emparejados, nunca como cuarto grupo humano.

## 3. Resultado primario: recomendación

**Preferencia para revisión: Opción B, puntuación global ordinal independiente 1–5**, con anclajes globales explícitos y calibración previa. Las cinco dimensiones D1–D5 se mantienen como resultados secundarios/descriptivos por dimensión.

Justificación:
- evita asumir, sin validación, que exactitud, cobertura, trazabilidad, clasificación e incertidumbre forman una escala unidimensional aditiva;
- conserva una métrica ordinal de calidad global coherente con la formulación original de la propuesta experimental;
- permite que las dimensiones expliquen fortalezas y debilidades sin ocultarlas dentro de un promedio.

Condición necesaria: antes de aprobar esta opción, ampliar la rúbrica con anclajes observables para cada nivel global 1–5, instrucciones para separar calidad global de las cinco dimensiones, y reglas explícitas para desacuerdo, faltantes y NO EVALUABLE. La puntuación global no debe calcularse a partir de D1–D5.

La Opción A (media simple D1–D5) sigue siendo alternativa válida solo si el responsable estadístico justifica la agregación como índice operativo y predefine el tratamiento de dimensiones no evaluables. No elegir entre A y B mirando resultados.

## 4. Contraste primario: decisión vinculada a la pregunta científica

Hay dos preguntas diferentes y no deben mezclarse:

- **Efecto de añadir IA:** HUMAN_AI frente a HUMAN_ONLY.
- **Valor incremental del entorno instrumentado:** HUMAN_AI_ENVIRONMENT frente a HUMAN_AI.

Si la hipótesis central de Ω11 es que la instrumentación del entorno aporta valor más allá de la colaboración humano–IA, se recomienda como contraste primario el segundo. Si la pregunta principal es si la asistencia IA mejora el trabajo humano, se recomienda el primero.

El tercer contraste (HUMAN_AI_ENVIRONMENT frente a HUMAN_ONLY) puede quedar secundario. AI_ONLY se informa por separado como referencia descriptiva emparejada, sin inferencia causal sobre personas.

**No se fija contraste primario en este memo.** La elección depende de la pregunta principal que el responsable quiera responder. La hipótesis, dirección, diferencia mínima de interés y ajuste por multiplicidad deben congelarse antes del estudio.

## 5. Evaluadores

Mantener dos evaluadores independientes y ciegos en la medida posible. Conservar sus puntuaciones originales. No promediar ni adjudicar antes de estimar concordancia.

La regla de resultado por tarea (promedio de dos puntuaciones, modelo que incluya evaluador o adjudicación por tercer evaluador) debe elegirse antes de observar resultados y revisarse con el responsable estadístico. Informar el grado de cegamiento percibido.

## 6. Tamaño muestral

No es metodológicamente correcto calcular N sin:
- contraste primario y diferencia mínima relevante;
- varianza/distribución del resultado global;
- estructura de tareas por participante y variación por material;
- alfa y potencia o precisión objetivo;
- multiplicidad, abandono y faltantes sustentados.

Próximo entregable estadístico, una vez fijadas esas decisiones: simulación de potencia/precisión del modelo mixto con escenarios de parámetros respaldados y análisis de sensibilidad. No usar resultados sintéticos de CI ni el tamaño técnico de Ω10 como estimaciones humanas.

## 7. Decisiones que requieren confirmación

| Decisión | Recomendación para revisión | Estado |
|---|---|---|
| Diseño | Entre sujetos, tres brazos humanos | Pendiente |
| Resultado primario | Global ordinal 1–5 con anclajes nuevos | Pendiente |
| D1–D5 | Secundarios por dimensión | Pendiente |
| Contraste primario | Elegir según pregunta central: IA o entorno incremental | Pendiente |
| AI_ONLY | Referencia descriptiva emparejada | Pendiente |
| Evaluadores | Dos independientes, ciegos; conservar originales | Pendiente |
| Tamaño muestral | Simulación después de cerrar estimando y parámetros | Pendiente |

## 8. Límite de autorización

Este memo no cambia el estado **NO INICIAR**. No autoriza reclutamiento, consentimiento, sesiones, captura de datos, análisis confirmatorio ni ascenso de autonomía. Toda decisión debe revisarse y aprobarse por las personas responsables, y las puertas éticas, legales y de privacidad aplicables deben completarse antes de cualquier actividad con participantes.
