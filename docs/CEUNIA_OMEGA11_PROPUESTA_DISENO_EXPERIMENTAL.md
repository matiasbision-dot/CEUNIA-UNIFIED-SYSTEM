# CEUNIA Ω11 — Propuesta de diseño experimental v0.1

**Estado:** PROPUESTA PARA DECISIÓN Y REVISIÓN. No es un prerregistro aprobado. No autoriza reclutamiento ni recolección.  
**Documento relacionado:** `docs/CEUNIA_OMEGA11_PILOTO_HUMANO_IA_ENTORNO.md`

## 1. Decisión metodológica central

Se recomienda un **diseño mixto con tres brazos humanos y un brazo AI_ONLY de referencia**, evitando tratar AI_ONLY como un grupo de participantes humanos.

- **Contraste primario:** HUMAN_ONLY vs HUMAN_AI vs HUMAN_AI_ENVIRONMENT. Estos tres brazos permiten estimar diferencias de desempeño entre modalidades de trabajo humano, con asignación aleatoria si el reclutamiento y el contexto lo permiten.
- **Referencia AI_ONLY:** ejecutar el sistema sobre los mismos materiales y bajo instrucciones congeladas. Informar su desempeño como referencia de sistema, no como cuarto grupo humano ni como evidencia causal de un efecto sobre personas.
- **Contraste incremental de entorno:** HUMAN_AI vs HUMAN_AI_ENVIRONMENT, siempre que ambos brazos compartan interfaz, modelo, instrucciones, permisos y procedimiento, y que la instrumentación ambiental sea la única diferencia planificada.

Esta estructura conserva las cuatro condiciones conceptuales de Ω10 y mejora la interpretación estadística.

## 2. Tarea candidata

**Tarea propuesta:** producir un resumen breve y una clasificación temática estructurada de textos públicos no sensibles.

Cada unidad de tarea tendría:
1. un texto fuente autorizado;
2. un resumen con límite de extensión;
3. una clasificación mediante categorías definidas antes del estudio;
4. referencias a fragmentos que respalden las afirmaciones principales;
5. una declaración explícita de incertidumbre o información insuficiente.

No incluir consejos médicos, legales, financieros, políticos personalizados ni decisiones sobre personas. Excluir textos con datos personales/sensibles, contenido confidencial, material de licencia incierta o información que pueda facilitar daño.

La tarea solo se convierte en definitiva tras revisar fuentes, licencias, categorías y rúbrica.

## 3. Unidad de análisis y estructura de datos

- Unidad de asignación humana: participante, salvo que un diseño intra-sujeto sea justificado y contrabalanceado.
- Unidad de observación: tarea realizada dentro de una condición.
- Unidad primaria de análisis propuesta: puntuación de calidad por tarea, con estructura jerárquica que contemple tareas y participantes.
- AI_ONLY: observaciones de sistema por tarea, separadas de las observaciones humanas.
- No contar cada tarea de un mismo participante como una persona independiente.

Si se elige un diseño entre sujetos, asignar participantes aleatoriamente a uno de los tres brazos humanos. El brazo AI_ONLY ejecuta una réplica de los materiales emparejados. Si se elige un diseño intra-sujeto, justificar aprendizaje, fatiga, transferencia y orden, y definir contrabalanceo antes del prerregistro.

## 4. Resultado primario propuesto

**Calidad global de la respuesta, puntuación ordinal de 1 a 5**, aplicada por dos evaluadores independientes y ciegos a la condición, con rúbrica congelada antes de la recolección.

Dimensiones de la rúbrica:
- exactitud respecto del texto fuente;
- cobertura de los puntos centrales;
- trazabilidad de afirmaciones a fragmentos;
- clasificación conforme a categorías predefinidas;
- calibración: reconocer ambigüedad o falta de información.

La regla para combinar dimensiones en una puntuación global, la ponderación y el tratamiento de desacuerdos deben definirse y calibrarse antes del estudio. Si no se logra acuerdo aceptable entre evaluadores en un ensayo técnico sin participantes, revisar la rúbrica y repetir la calibración antes de reclutar.

**Resultados secundarios:** tiempo por tarea; errores factuales; afirmaciones sin respaldo; omisiones críticas; correcciones; tasa de abstención justificada; latencia/fallos técnicos; coste operativo. Carga percibida solo si se justifica, se informa y se aprueba su recolección.

No sumar dimensiones en un índice post hoc. Informar cada dimensión por separado además de la métrica primaria predefinida.

## 5. Evaluación ciega y control de sesgo

- Eliminar de las salidas los metadatos que revelen la condición, sin alterar el contenido evaluado.
- Asignar identificadores aleatorios a las respuestas.
- Dos evaluadores puntúan independientemente.
- Definir antes del estudio el estadístico de concordancia, el umbral de calibración y el procedimiento para resolver discrepancias.
- Si la condición puede inferirse del estilo de salida, reconocer el límite y registrar la percepción de cegamiento de los evaluadores.
- El operador de seguridad de AI_ONLY registra intervenciones y no redacta ni corrige resultados.

## 6. Contrastes propuestos

**Primario:** diferencia en calidad global entre los tres brazos humanos, con contrastes previamente ordenados y corrección por multiplicidad si corresponde.

**Secundarios:**
- HUMAN_AI frente a HUMAN_ONLY: asociación/efecto de añadir asistencia de IA bajo el diseño asignado.
- HUMAN_AI_ENVIRONMENT frente a HUMAN_AI: efecto incremental del entorno instrumentado, si la única diferencia planificada es el entorno.
- AI_ONLY frente a cada brazo humano: referencia descriptiva por tarea, sin interpretarlo como comparación de grupos humanos equivalentes.

La hipótesis direccional, el orden de contrastes, el estimando, el modelo estadístico y el ajuste por multiplicidad permanecen **PENDIENTES** hasta la revisión estadística y el prerregistro final.

## 7. Tamaño de muestra

**No fijar un número todavía.** Calcularlo cuando se disponga de:
- estimación justificable de variabilidad de la métrica primaria;
- diferencia mínima de interés práctico;
- correlación intra-participante si hay medidas repetidas;
- número de brazos y contrastes;
- tasa prevista de datos faltantes/abandono, sustentada y no inventada;
- nivel de error y potencia o precisión deseados.

La estimación puede provenir de literatura pertinente o de un ensayo técnico con datos sintéticos/públicos autorizados, claramente separado del estudio principal. No usar un piloto con participantes sin las autorizaciones aplicables.

## 8. Entorno instrumentado

Para HUMAN_AI_ENVIRONMENT, limitar la instrumentación a señales técnicas declaradas antes del estudio: latencia, disponibilidad, errores, pérdida de conexión y eventos de interfaz estrictamente necesarios. No registrar pulsaciones, pantalla, audio, ubicación ni comportamiento personal por defecto.

Definir exactamente qué señal recibe el sistema, qué decisión puede modificar y qué queda fuera de su alcance. Si el entorno solo registra telemetría y no cambia información disponible o decisiones, describirlo como condición instrumentada, no como agente ambiental que influye en la tarea.

## 9. Criterios para aceptar el diseño final

Antes del prerregistro final deben aprobarse:
- [ ] tarea, fuentes y licencias;
- [ ] población y criterios de inclusión/exclusión;
- [ ] diseño entre sujetos o intra-sujeto;
- [ ] definición de entorno y diferencia exacta entre brazos;
- [ ] rúbrica y regla de puntuación;
- [ ] calibración y concordancia de evaluadores;
- [ ] hipótesis, estimando y contrastes;
- [ ] cálculo de muestra;
- [ ] plan estadístico y multiplicidad;
- [ ] revisión ética, legal y de privacidad;
- [ ] consentimiento, retiro y gestión de incidentes;
- [ ] congelamiento de versiones, código y hashes.

## 10. Estado y límites

**Estado: PROPUESTA NO APROBADA.** La recomendación de diseño no reemplaza decisiones del responsable del estudio, revisión estadística independiente ni revisión ética/legal/privacidad. No se han reclutado participantes, recogido datos ni ejecutado sesiones. No hay resultados humanos que reportar.


## 11. Plan estadístico asociado

La propuesta se desarrolla en `docs/CEUNIA_OMEGA11_PLAN_ESTADISTICO.md`. Allí se identifican decisiones que requieren resolución antes del prerregistro, incluida la discrepancia entre la calidad global ordinal 1–5 y la media simple D1–D5, la elección del contraste primario, el diseño, el modelo de dependencia, la concordancia y el cálculo de muestra. Ninguna de esas decisiones se considera aprobada por la mera incorporación del documento.
