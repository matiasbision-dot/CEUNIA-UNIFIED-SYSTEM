# CEUNIA Ω11 — Preparación de piloto humano–IA–entorno

**Versión:** 0.1  
**Estado:** BORRADOR PARA REVISIÓN. No autoriza reclutamiento, recolección de datos, intervención con participantes ni despliegue.  
**Relación:** desarrolla la pista de piloto humano prevista en `docs/CEUNIA_OMEGA10_PROTOCOL.md`; no reemplaza Ω10 ni altera sus resultados.

## 1. Propósito y límites

Preparar un piloto pequeño, de bajo riesgo y supervisado para evaluar diferencias observables entre cuatro condiciones de trabajo. El piloto estudia desempeño, calidad, coordinación, carga percibida voluntariamente y comportamiento del entorno. No mide ni presupone conciencia subjetiva.

**No objetivos:** demostrar conciencia; probar autonomía general; tomar decisiones sobre personas; evaluar salud, empleo, crédito, educación, justicia o seguridad; inferir rentabilidad; conceder permisos; ejecutar acciones externas sin confirmación humana.

## 2. Tarea candidata recomendada

Como punto de partida, considerar una tarea reversible y sin consecuencias personales: **resumir y clasificar un conjunto de textos públicos no sensibles**, con una rúbrica explícita de exactitud, cobertura, trazabilidad de afirmaciones y tiempo.

La tarea definitiva debe aprobarse antes del prerregistro. No usar conversaciones privadas, datos personales, datos sensibles, material confidencial ni contenido cuyo uso no esté autorizado. Si no se puede establecer una fuente lícita y un conjunto equivalente para las cuatro condiciones, no iniciar.

## 3. Cuatro condiciones

1. **HUMAN_ONLY:** participante realiza la tarea con herramientas y guía documentadas, sin asistencia de IA.
2. **AI_ONLY:** sistema de IA realiza la tarea con el mismo material, instrucciones, rúbrica y límites; un operador supervisa sin intervenir en la respuesta salvo por seguridad.
3. **HUMAN_AI:** participante trabaja con IA bajo roles y reglas de interacción predefinidos; la persona conserva la decisión final.
4. **HUMAN_AI_ENVIRONMENT:** misma colaboración, con un entorno instrumentado y delimitado. Registrar solo señales técnicas previamente declaradas, por ejemplo latencia, disponibilidad y errores.

Cada bloque utiliza el mismo material o materiales equivalentes previamente emparejados. Aleatorizar el orden cuando sea viable y registrar la asignación. Evitar que una persona vea la misma tarea varias veces si eso produce aprendizaje o contaminación; si se usa diseño intra-sujeto, documentar contrabalanceo y efectos de orden.

## 3 bis. Reglas metodológicas para hacer comparables las condiciones

Las cuatro condiciones no tienen necesariamente la misma unidad humana de observación: **AI_ONLY no incluye a un participante ejecutando la tarea**, mientras que HUMAN_ONLY, HUMAN_AI y HUMAN_AI_ENVIRONMENT sí. Por eso, no presentar una comparación global como si las cuatro condiciones fueran grupos humanos equivalentes.

Antes del prerregistro, elegir y justificar una de estas estrategias:

- **Comparación por tarea emparejada:** cada condición resuelve un conjunto de tareas equivalentes; la unidad primaria es la tarea/bloque, y la variabilidad entre participantes se modela por separado en las condiciones con personas.
- **Diseño mixto:** comparar por separado (a) desempeño de AI_ONLY frente a resultados de tarea de los brazos humanos, y (b) efecto incremental de IA/entorno dentro de los brazos con participantes. Definir de antemano los contrastes primarios y secundarios.

No mezclar sin ajuste tareas, participantes y sesiones como si fueran observaciones independientes. Si un participante realiza más de una tarea, contemplar la dependencia intra-participante en el análisis.

Para evitar confundir el efecto del entorno con diferencias de interfaz, proporcionar la misma interfaz base, instrucciones, acceso a materiales y límites a todas las condiciones siempre que sea viable. En HUMAN_AI_ENVIRONMENT, especificar qué señales adicionales observa el sistema, qué decisiones puede afectar y qué permanece idéntico. Si la interfaz o las herramientas difieren, documentarlo como parte de la intervención.

La evaluación de calidad debe realizarla una persona evaluadora que desconozca la condición, usando identificadores aleatorios y salidas sin metadatos que revelen el brazo. Si el cegamiento no es posible, declararlo y usar doble evaluación independiente o una comprobación de concordancia previamente definida.

En AI_ONLY, el operador de seguridad no debe redactar, corregir ni mejorar la respuesta evaluada. Toda intervención por seguridad se registra y la tarea se marca según una regla de exclusión o análisis definida antes del estudio. La supervisión de seguridad no equivale a participación humana en la producción del resultado.

## 4. Puertas obligatorias antes de cualquier participante

El piloto permanece en **NO INICIAR** hasta que todas las puertas aplicables estén documentadas:

- [ ] Tarea, fuentes, población y contexto delimitados.
- [ ] Revisión ética independiente adecuada al contexto y determinación documentada de si se requiere aprobación formal.
- [ ] Revisión legal y de privacidad aplicable en la jurisdicción correspondiente.
- [ ] Responsable humano del estudio y responsable de incidentes identificados.
- [ ] Consentimiento informado, específico, comprensible y revocable aprobado.
- [ ] Aviso claro de que participar es voluntario y no afecta derechos, servicios, empleo ni beneficios.
- [ ] Plan de minimización, acceso, conservación y eliminación de datos aprobado.
- [ ] Evaluación de riesgos, seguridad y posibles efectos adversos completada.
- [ ] Rúbrica, métricas, tamaño de muestra, análisis y exclusiones prerregistrados.
- [ ] Versiones de modelos, prompts, herramientas, configuración y código fijados.
- [ ] Plan de parada, retiro, soporte y comunicación de incidentes probado.
- [ ] Revisión independiente del protocolo y autorización explícita de inicio.

La lista no es una certificación legal o ética. La revisión debe realizarla una instancia competente para el contexto real.

## 5. Consentimiento y retiro

Antes de participar, cada persona debe recibir una explicación clara de: propósito; condiciones; duración; qué datos se registran; qué datos no se registran; riesgos e incomodidades previsibles; quién accede a los datos; plazo de conservación; contacto responsable; y cómo retirarse.

El retiro no requiere justificación y no debe generar penalización. Explicar por adelantado qué datos pueden eliminarse y qué registros agregados o anonimizados podrían conservarse, sujeto a revisión legal y ética. No recopilar voz, imagen, ubicación precisa, identificadores directos ni datos sensibles salvo necesidad justificada y aprobación específica.

## 6. Métricas y análisis predefinidos

**Métrica primaria propuesta:** puntuación de calidad de la tarea según rúbrica ciega, definida y calibrada antes del piloto. Si la rúbrica no permite una evaluación reproducible, detener y rediseñar antes de reclutar.

**Secundarias:** tiempo de finalización; completitud; errores críticos y menores; afirmaciones sin respaldo; número de correcciones; tasa de aceptación/rechazo de sugerencias; carga percibida voluntariamente informada; latencia y fallos técnicos; coste operativo medido.

No combinar dimensiones en un índice único. Informar resultados por condición, dispersión, datos faltantes, intervalos de incertidumbre, desviaciones y eventos adversos. No seleccionar la métrica ganadora después de observar los datos.

El tamaño de muestra debe justificarse mediante una estimación de precisión o potencia acorde con la métrica primaria y el diseño. El umbral técnico de 30 bloques de Ω10 no equivale automáticamente a una muestra suficiente para este piloto.

## 7. Seguridad, control y Punto Albedrío

- La IA no contacta participantes, publica, compra, vende, envía mensajes ni modifica sistemas externos.
- La persona conserva control y decisión final en la condición HUMAN_AI.
- El operador puede pausar o detener cualquier sesión.
- Los permisos son mínimos, específicos, temporales y revocables.
- Toda intervención, corrección, detención y desviación se registra sin incluir datos personales innecesarios.
- Ningún resultado habilita autonomía adicional, despliegue productivo o ampliación de permisos.

Antes de cada sesión, el Punto Albedrío verifica: propósito, autorización, fuentes, incertidumbre, alternativas, reversibilidad, riesgos, datos tratados y responsable de detener.

## 8. Criterios de parada inmediata

Detener la sesión y escalar al responsable si ocurre cualquiera de los siguientes eventos: retiro del consentimiento; malestar o riesgo no previsto; exposición de datos; acceso no autorizado; salida de los límites de la tarea; recomendación o acción de alto impacto; pérdida de integridad del registro; fallo que impida supervisión; o desviación material del protocolo.

No reanudar hasta documentar el incidente, evaluar el impacto y obtener autorización del responsable correspondiente. Un incidente grave puede cancelar el piloto.

## 9. Registro de evidencia

Por cada versión y sesión autorizada, conservar de forma segura y minimizada:

- identificador seudónimo del bloque, nunca nombre en el dataset analítico;
- versión y hash del protocolo, rúbrica, código y configuración;
- condición y orden asignados;
- versiones del modelo y herramientas;
- métricas, tiempos, errores y eventos definidos;
- exclusiones, datos faltantes y desviaciones;
- registro de consentimiento separado del dataset analítico;
- decisiones de revisión, incidentes y cierre.

SHA-256 permite verificar integridad del contenido, no demostrar por sí solo autoría, veracidad, consentimiento o procedencia. No publicar datos individuales ni material que permita reidentificación.

## 10. Reglas de interpretación

- **Favorable:** evidencia compatible con la hipótesis en esta tarea y contexto; requiere replicación.
- **Nulo:** conservar y reportar sin ocultarlo.
- **Negativo:** analizar y reportar sin cambiar retrospectivamente la hipótesis primaria.
- **Inconcluso:** declarar si faltan datos, hay desviaciones o la precisión es insuficiente.
- **Incidente:** informar el impacto y la respuesta de acuerdo con el plan aprobado.

No generalizar a otras tareas, personas, modelos o entornos sin nuevas pruebas. No convertir resultados de desempeño en afirmaciones sobre conciencia, valor humano o autonomía.

## 11. Secuencia de ejecución condicionada

1. Completar la definición de tarea y población.
2. Obtener revisión ética, legal y de privacidad aplicable.
3. Congelar protocolo, rúbrica, análisis y configuración.
4. Realizar ensayo técnico sin participantes con datos sintéticos o públicos autorizados.
5. Revisar el ensayo y cerrar defectos.
6. Obtener autorización explícita de inicio.
7. Ejecutar únicamente las sesiones aprobadas, bajo supervisión.
8. Auditar integridad, desviaciones e incidentes.
9. Analizar según el prerregistro y publicar resultados agregados adecuados.
10. Someter conclusiones a revisión independiente antes de proponer una nueva fase.

## 12. Estado de decisión

**Estado inicial: NO INICIAR.**  
**Razón:** aún no se han especificado tarea final, población, jurisdicción operativa, responsables, revisión ética/legal, consentimiento aprobado ni prerregistro completo.

La transición a **LISTO PARA AUTORIZACIÓN** requiere completar y revisar las puertas de la sección 4. La transición a **AUTORIZADO** requiere aprobación documentada de las instancias responsables. La transición a **EN CURSO** requiere además la decisión explícita de inicio del responsable del estudio.

Este documento prepara el trabajo; no recluta, no obtiene consentimiento, no recopila datos y no inicia un estudio.


## 12. Esquema de datos y minimización

La propuesta de estructura analítica y separación de identidad se documenta en `docs/CEUNIA_OMEGA11_ESQUEMA_DATOS_MINIMOS.md`, con JSON Schema en `schemas/omega11_evaluation_record.schema.json`. La condición experimental no se expone en los registros de evaluación ciega; los códigos seudónimos no se consideran anónimos si existe posibilidad de vinculación. Consentimientos y claves de correspondencia quedan fuera del repositorio y de los artefactos CI.

La definición de responsables, accesos, conservación, eliminación, base jurídica y aprobación de privacidad/ética continúa pendiente. El estado permanece **NO INICIAR**.


## 13. Análisis estadístico previo

El documento `docs/CEUNIA_OMEGA11_PLAN_ESTADISTICO.md` organiza las decisiones pendientes y propone alternativas para revisión independiente. Se detecta y mantiene explícita una discrepancia por resolver entre la puntuación global ordinal 1–5 de la propuesta de diseño y el compuesto D1–D5 de la rúbrica. No se fija tamaño de muestra ni potencia sin parámetros sustentados. El estado del piloto permanece **NO INICIAR**.


## 14. Metaobservador Ambiental Adaptativo

La definición técnica de la intervención ambiental v0.1 se encuentra en `docs/CEUNIA_OMEGA11_METAOBSERVADOR_AMBIENTAL_ADAPTATIVO.md`. El prototipo consume exclusivamente telemetría técnica declarada (latencia, disponibilidad, errores, pérdida de conexión y hora de observación), clasifica el estado del entorno y emite recomendaciones no ejecutables.

El MAA no reinicia servicios, cambia modelos, modifica permisos, contacta participantes ni ejecuta acciones externas. Las condiciones HUMAN_AI y HUMAN_AI_ENVIRONMENT deberán diferir únicamente por la capa MAA preespecificada, manteniendo equivalentes los demás factores relevantes. Los umbrales actuales son valores iniciales de software, no parámetros validados; deben calibrarse en ensayo técnico y congelarse antes del prerregistro.

La integración documental y el prototipo no cambian el estado **NO INICIAR** ni constituyen despliegue o validación humana.
