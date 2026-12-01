# CEUNIA Ω11 — Memo de decisiones metodológicas para revisión

**Versión:** 0.2  
**Estado:** recomendación técnica alineada con la pregunta central elegida por el fundador; pendiente de revisión estadística independiente y aprobación formal del responsable del estudio. No sustituye revisión ética, legal ni de privacidad.  
**Pregunta central elegida:** ¿qué valor adicional aporta la integración humano–IA–entorno, más allá de la colaboración humano–IA?

## 1. Pregunta y estimando principal propuestos

La pregunta primaria se centra en el **valor incremental del entorno instrumentado** cuando ya existe colaboración humano–IA.

- Condición de referencia: HUMAN_AI.
- Condición de intervención: HUMAN_AI_ENVIRONMENT.
- Estimando propuesto: diferencia entre condiciones en la calidad global de las entregas por tarea, bajo el diseño asignado y en la población/tarea que se definan.
- Contraste primario: **HUMAN_AI_ENVIRONMENT frente a HUMAN_AI**.

La interpretación causal solo será válida si el diseño, la asignación y la ejecución aíslan el entorno instrumentado como diferencia planificada. Interfaz, modelo, versión, instrucciones, materiales, permisos, tiempo disponible y asistencia deben mantenerse equivalentes en ambos brazos, salvo los elementos del entorno definidos previamente.

## 2. Condiciones comparativas

Se conservan tres brazos humanos:
1. HUMAN_ONLY: referencia de trabajo humano sin asistencia de IA.
2. HUMAN_AI: colaboración humano–IA sin la intervención ambiental adicional.
3. HUMAN_AI_ENVIRONMENT: colaboración humano–IA con el entorno instrumentado definido en el protocolo.

AI_ONLY permanece como referencia técnica separada, ejecutada sobre materiales emparejados. No constituye un grupo humano ni forma parte del contraste primario.

El contraste HUMAN_AI frente a HUMAN_ONLY queda como secundario. HUMAN_AI_ENVIRONMENT frente a HUMAN_ONLY queda como contraste secundario de efecto total. Debe preespecificarse el control de multiplicidad si estos contrastes se consideran confirmatorios.

## 3. Definición operacional del entorno

La expresión “entorno” no debe quedar abstracta. Antes del prerregistro se debe especificar:
- qué señales técnicas recibe el sistema (por ejemplo, latencia, disponibilidad, errores o pérdida de conexión);
- cómo se obtienen y con qué frecuencia;
- qué información adicional, si alguna, se presenta al participante;
- qué decisión o adaptación puede activar el sistema;
- qué acciones quedan prohibidas;
- qué eventos se registran para auditar el mecanismo.

Si el entorno solo registra telemetría y no modifica la información disponible ni las decisiones, la condición debe describirse como **condición instrumentada**, no como un agente ambiental que influye en la tarea.

No registrar pulsaciones, pantalla, audio, ubicación ni comportamiento personal por defecto. Cualquier dato adicional requiere justificación, minimización y revisión de privacidad/ética.

## 4. Resultado primario propuesto

Se mantiene como recomendación para revisión la **puntuación global ordinal independiente 1–5**, con anclajes observables propios. D1–D5 se informan por separado como dimensiones secundarias/descriptivas y no se promedian para fabricar la puntuación global.

Antes de aprobarla, ampliar la rúbrica con:
- anclajes completos para niveles 1–5;
- reglas para NO EVALUABLE y datos faltantes;
- instrucciones para dos evaluadores independientes;
- procedimiento de discrepancia y adjudicación;
- calibración técnica y criterio de concordancia justificado antes del estudio.

La calidad global no debe confundirse con velocidad, coste, seguridad ni autonomía. Esos resultados se reportan por separado.

## 5. Diseño recomendado para revisión

Preferencia provisional: diseño entre sujetos con asignación aleatoria a los tres brazos humanos, si es viable. Reduce transferencia de aprendizaje y arrastre entre condiciones. Su coste es un mayor requerimiento de participantes y la necesidad de modelar variación entre personas y tareas.

La unidad de asignación sería el participante; la unidad observada, la entrega/tarea. El análisis deberá modelar la dependencia de tareas repetidas dentro de participante y la dificultad/material cuando corresponda. La decisión final depende de revisión independiente y viabilidad.

## 6. Modelo y contraste

Si se aprueba diseño entre sujetos y resultado ordinal global, candidato principal: modelo ordinal acumulativo mixto, con condición como efecto fijo y efectos aleatorios que representen participante y tarea/material según la estructura real. Comprobar el supuesto de odds proporcionales y predefinir una alternativa si no se sostiene.

Reportar distribución por categoría, probabilidades predichas y contraste marginal HUMAN_AI_ENVIRONMENT vs HUMAN_AI con intervalo de confianza del 95%. No limitar el reporte a coeficientes log-odds.

## 7. Tamaño muestral y potencia

No se fija N en esta versión. El cálculo requiere diferencia mínima de interés práctico, distribución/variabilidad del resultado ordinal, dependencia por participante y tarea, alfa, potencia o precisión objetivo, multiplicidad y pérdidas justificadas.

Una vez revisados esos parámetros, realizar simulación de potencia/precisión del modelo ordinal mixto y análisis de sensibilidad. Los resultados sintéticos de CI y Ω10 no son estimaciones humanas y no deben alimentar el cálculo salvo como prueba del código, nunca como parámetros empíricos.

## 8. Decisiones que siguen pendientes

| Decisión | Estado |
|---|---|
| Pregunta central: valor incremental humano–IA–entorno | **Elegida por el fundador** |
| Contraste primario propuesto: HUMAN_AI_ENVIRONMENT vs HUMAN_AI | Pendiente de aprobación estadística |
| Definición operacional del entorno y mecanismo de influencia | Pendiente |
| Diseño entre sujetos | Recomendación, pendiente |
| Resultado global ordinal 1–5 y anclajes | Recomendación, pendiente |
| D1–D5 como dimensiones secundarias | Recomendación, pendiente |
| Modelo ordinal mixto y estructura de efectos | Pendiente |
| Diferencia mínima relevante y parámetros | Pendiente |
| Tamaño muestral y simulación | Pendiente |
| Revisión ética, legal y de privacidad | Pendiente |

## 9. Límite de autorización

La elección de la pregunta central no equivale a aprobar el diseño ni autoriza el estudio. El estado permanece **NO INICIAR**. No iniciar reclutamiento, consentimiento, sesiones ni captura de datos hasta completar las revisiones aplicables, el prerregistro y la autorización explícita documentada. No se habilita ascenso automático de autonomía.
