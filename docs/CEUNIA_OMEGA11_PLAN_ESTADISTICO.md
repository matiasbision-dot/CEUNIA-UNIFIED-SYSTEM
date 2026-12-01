# CEUNIA Ω11 — Plan estadístico y decisión de estimandos v0.1

**Estado:** PROPUESTA METODOLÓGICA PARA REVISIÓN ESTADÍSTICA INDEPENDIENTE. No es un plan confirmatorio aprobado, no fija tamaño de muestra y no autoriza reclutamiento ni recolección.

## 1. Propósito y principio de separación

Este documento traduce la propuesta de diseño Ω11 en decisiones estadísticas que deben resolverse antes del prerregistro. No se presentan resultados humanos. No se asignan valores hipotéticos como si fueran datos observados.

Se mantienen separadas:
- tres condiciones con participantes: HUMAN_ONLY, HUMAN_AI y HUMAN_AI_ENVIRONMENT;
- AI_ONLY como referencia de sistema sobre materiales emparejados, no como grupo humano;
- calidad de producto, tiempo, errores, colaboración, señales del entorno, coste y seguridad como resultados distintos.

## 2. Estructura de datos y unidades

**Estructura propuesta, pendiente de aprobación:**
- participante: unidad de asignación si se elige diseño entre sujetos;
- tarea: unidad de producto evaluado;
- sesión: unidad operativa que agrupa tareas y eventos;
- evaluador: fuente de medición repetida;
- brazo/condición: intervención asignada.

Una persona que realiza varias tareas aporta observaciones correlacionadas. Las tareas compartidas por varios participantes también pueden inducir dependencia por dificultad del material. El análisis no debe tratar cada fila como independiente.

**Decisión pendiente:** elegir diseño entre sujetos o intra-sujeto. La propuesta inicial favorece entre sujetos para reducir transferencia y aprendizaje, pero requiere reclutamiento suficiente por brazo. Si se opta por intra-sujeto, definir contrabalanceo, periodo, arrastre, fatiga y tratamiento del orden antes de congelar el protocolo.

## 3. Resultado primario: decisión que no debe quedar ambigua

Los documentos vigentes contienen dos formulaciones todavía no armonizadas:
- la propuesta experimental define calidad global ordinal de 1 a 5;
- la rúbrica define una media simple de D1–D5 solo cuando las cinco dimensiones son evaluables.

No se deben tratar como la misma variable sin decisión explícita. Antes del prerregistro, el responsable estadístico debe seleccionar una sola:

**Opción A, resultado compuesto:** media simple de D1–D5, rango 1–5, solo cuando todas las dimensiones sean evaluables. Justificar que las cinco dimensiones pueden agregarse; reportar siempre cada dimensión por separado. La unidad de resultado es la entrega/tarea.

**Opción B, resultado ordinal global:** incorporar a la rúbrica un anclaje independiente para una calificación global 1–5, evaluada por los dos jueces sin calcularla a partir de D1–D5. Definir sus anclajes, regla de adjudicación y tratamiento de faltantes antes de la calibración.

**Estado:** PENDIENTE. No seleccionar retrospectivamente la opción que produzca el resultado más favorable.

## 4. Estimando y contrastes

Estimando propuesto para los brazos humanos: diferencia media (si opción A) o diferencia en distribución/probabilidad ordinal (si opción B) de calidad de tarea entre condiciones, en la población y tarea que se definan.

Contrastes candidatos:
1. HUMAN_AI frente a HUMAN_ONLY: diferencia asociada a añadir IA.
2. HUMAN_AI_ENVIRONMENT frente a HUMAN_AI: diferencia incremental asociada al entorno instrumentado.
3. HUMAN_AI_ENVIRONMENT frente a HUMAN_ONLY: diferencia total entre modalidades.

**Decisión pendiente:** elegir un único contraste primario y clasificar los otros como secundarios. Si se mantienen varios contrastes confirmatorios, fijar una estrategia de control de error familiar (por ejemplo, Holm) y el orden de pruebas antes de observar datos. No usar AI_ONLY para inferir diferencias entre grupos humanos.

AI_ONLY se informa como referencia descriptiva por tarea emparejada, con diferencias e intervalos claramente etiquetados como comparaciones de sistema y sin atribución causal a un brazo humano.

## 5. Modelo estadístico candidato

La especificación final depende del diseño y de la decisión sobre resultado primario.

**Si diseño entre sujetos y resultado compuesto (Opción A):**
- modelo lineal mixto con condición como efecto fijo;
- intercepto aleatorio de participante;
- efecto de tarea/material si los materiales se reutilizan entre participantes, y estructura adicional solo si está justificada;
- estimación de diferencias marginales por contraste preespecificado;
- intervalos de confianza del 95%, con errores estándar compatibles con la estructura de agrupamiento;
- análisis de sensibilidad robusto a asimetría, techo/suelo y distribución no normal del compuesto.

**Si diseño entre sujetos y resultado ordinal (Opción B o dimensiones D1–D5):**
- modelo ordinal acumulativo mixto (enlace logit o probit a fijar);
- condición como efecto fijo y efectos aleatorios que reflejen participante y tarea cuando el diseño lo requiera;
- comprobar supuesto de odds proporcionales; si no es razonable, especificar alternativa antes de interpretar;
- reportar probabilidades predichas por categoría y contrastes marginales, no solo coeficientes log-odds.

**Si diseño intra-sujeto:**
- incluir condición, periodo/orden y efectos de arrastre preespecificados;
- modelar la correlación dentro de participante;
- analizar con un modelo mixto apropiado o método de aleatorización compatible con la asignación;
- no usar pruebas independientes que ignoren el emparejamiento.

**Evaluadores:** las puntuaciones de los dos evaluadores no se promedian ni adjudican antes de calcular concordancia. Definir si el resultado principal utiliza promedio, modelo con evaluador o adjudicación independiente. Preservar siempre las puntuaciones originales.

## 6. Concordancia y calibración

Antes del estudio:
- estimar acuerdo exacto y dentro de un punto por dimensión;
- kappa ponderado cuadráticamente por dimensión, con intervalo de incertidumbre;
- matriz de confusión y proporción de faltantes;
- reportar distribución de puntuaciones y posibles efectos de techo/suelo.

No imponer un umbral universal de kappa. El responsable estadístico debe definir un criterio de aceptación según el uso, el coste de desacuerdo y la prevalencia esperada de categorías. Si no se alcanza, revisar rúbrica y repetir calibración con un conjunto nuevo. El consenso posterior no reemplaza la concordancia independiente.

El calibrador sintético de CI verifica el cálculo y el pipeline solamente; no aporta estimaciones para elegir umbrales de evaluadores humanos.

## 7. Tamaño de muestra: cálculo, no adivinación

No se fija N en esta versión. El cálculo deberá basarse en:
- contraste primario y diferencia mínima de interés práctico;
- variabilidad del resultado primario, obtenida de fuente pertinente o ensayo técnico autorizado;
- correlación intra-participante si hay tareas repetidas;
- variabilidad entre tareas/materiales;
- número de brazos humanos y asignación;
- potencia y alfa o, alternativamente, precisión/anchura del intervalo;
- multiplicidad;
- abandono y datos faltantes, con justificación empírica;
- número de tareas por participante y límites operativos.

**Método recomendado:** simulación de potencia/precisión del modelo mixto final, usando rangos de parámetros sustentados y análisis de sensibilidad. Informar N por brazo, total, tareas por persona, supuestos y código. No usar los 30 bloques técnicos de Ω10 como tamaño de muestra humana.

Campos que deben completarse:
- diferencia mínima relevante: PENDIENTE
- desviación/varianza de referencia: PENDIENTE
- correlación intra-participante: PENDIENTE
- variación por tarea: PENDIENTE
- alfa y potencia/precisión objetivo: PENDIENTE
- ajuste por multiplicidad: PENDIENTE
- abandono esperado y fundamento: PENDIENTE
- N por brazo y total: PENDIENTE

## 8. Datos faltantes, exclusiones y desviaciones

Antes de iniciar, definir:
- diferencia entre tarea no iniciada, salida ausente, NO EVALUABLE y abandono;
- exclusiones técnicas permitidas, aplicadas sin conocer resultados cuando sea posible;
- análisis principal según asignación (si corresponde al diseño);
- tratamiento de datos faltantes y sensibilidad bajo supuestos explícitos;
- regla para intervenciones del operador en AI_ONLY;
- registro de desviaciones sin borrar observaciones originales.

No imputar automáticamente puntuaciones ni excluir casos por producir resultados desfavorables. No convertir NO EVALUABLE en puntuación neutral.

## 9. Resultados secundarios y multiplicidad

Tiempo, errores, afirmaciones sin respaldo, omisiones críticas, correcciones, abstención justificada, latencia, fallos, coste y carga percibida se reportan por separado. Clasificar como secundarios exploratorios o confirmatorios antes del estudio. Si hay múltiples pruebas confirmatorias, especificar ajuste. Evitar un índice único que mezcle calidad, coste, tiempo y seguridad.

Eventos de seguridad, detenciones, intervenciones y retiros se reportan descriptivamente con denominadores y contexto; no se diluyen dentro de una puntuación de calidad.

## 10. Sensibilidad y transparencia

Predefinir, según proceda:
- compuesto vs análisis por dimensión;
- evaluadores por separado vs agregación predefinida;
- análisis con y sin tareas técnicamente inválidas bajo regla ciega;
- supuestos de datos faltantes;
- sensibilidad a efectos de tarea/participante;
- robustez del modelo ordinal;
- análisis por orden/periodo si diseño intra-sujeto.

Publicar estimaciones, intervalos, distribuciones, faltantes, exclusiones, desviaciones y resultados nulos/negativos. No seleccionar solo métricas favorables.

## 11. Lista de decisiones para cerrar con el responsable estadístico

- [ ] Diseño entre sujetos o intra-sujeto.
- [ ] Opción A (compuesto D1–D5) u Opción B (calificación global ordinal).
- [ ] Contraste primario único.
- [ ] Estimando y población objetivo.
- [ ] Modelo y estructura de efectos aleatorios.
- [ ] Evaluación de dos jueces y regla de puntuación final.
- [ ] Criterio de concordancia justificado.
- [ ] Método de tamaño de muestra por simulación.
- [ ] Alfa/potencia o precisión y multiplicidad.
- [ ] Datos faltantes, exclusiones y desviaciones.
- [ ] Métricas secundarias y sensibilidad.
- [ ] Código, versiones y hashes congelados.

**Conclusión:** la arquitectura estadística queda especificada como propuesta auditable, pero las decisiones inferenciales esenciales y los parámetros empíricos continúan pendientes. No hay base para declarar potencia, tamaño muestral, significación o validez humana en esta etapa.
