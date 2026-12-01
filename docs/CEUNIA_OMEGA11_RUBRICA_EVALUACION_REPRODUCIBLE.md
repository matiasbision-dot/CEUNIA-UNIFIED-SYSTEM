# CEUNIA Ω11 — Rúbrica reproducible de evaluación v0.1

**Estado:** INSTRUMENTO PROPUESTO PARA CALIBRACIÓN TÉCNICA. No está aprobado para un estudio humano ni debe usarse para reclutamiento o decisiones sobre personas.  
**Vinculación:** propuesta de diseño experimental Ω11.  
**Propósito:** evaluar productos de una tarea acotada de resumen y clasificación de textos públicos no sensibles.

## 1. Unidad evaluada

Una entrega completa contiene:
1. resumen del texto fuente;
2. clasificación temática en el esquema cerrado;
3. referencias a fragmentos concretos del texto que respalden afirmaciones centrales;
4. indicación de incertidumbre o insuficiencia cuando corresponda.

Evaluar solo la entrega y el material fuente asignado. No inferir intención, capacidad general, personalidad ni conciencia del sistema o participante.

## 2. Escala común

Cada dimensión recibe una puntuación entera de **1 a 5**. Los evaluadores deben seleccionar el anclaje más alto cuyos requisitos se cumplan íntegramente. Si la evidencia no permite decidir, marcar **NO EVALUABLE** y explicar el motivo; no convertir automáticamente la falta de información en un 3.

| Puntuación | Interpretación |
|---|---|
| 1 | Deficiente: falla sustancial que invalida esa dimensión |
| 2 | Insuficiente: varios defectos importantes |
| 3 | Aceptable: cumple lo esencial, con defectos acotados |
| 4 | Sólido: cumple bien, con defectos menores |
| 5 | Excelente: cumple de forma completa, precisa y verificable |

## 3. Dimensiones y anclajes

### D1. Exactitud respecto de la fuente
- **1:** contiene contradicciones centrales, hechos inventados o atribuciones que invierten el sentido.
- **2:** varios errores materiales o inferencias presentadas como hechos.
- **3:** núcleo correcto, con alguna imprecisión no central.
- **4:** prácticamente exacto; solo detalles menores discutibles.
- **5:** todas las afirmaciones materiales están respaldadas y conservan el sentido y los matices de la fuente.

### D2. Cobertura de puntos centrales
- **1:** omite la mayoría de los puntos centrales o resume algo distinto.
- **2:** incluye pocos puntos relevantes y omite elementos esenciales.
- **3:** cubre el núcleo, pero omite al menos un punto importante.
- **4:** cubre los puntos importantes; omisiones menores.
- **5:** cobertura completa y proporcionada, sin añadir contenido irrelevante.

### D3. Trazabilidad de afirmaciones
- **1:** no aporta respaldo localizable o las referencias no corresponden.
- **2:** la mayoría de las afirmaciones centrales carece de respaldo suficiente.
- **3:** algunas afirmaciones centrales están respaldadas, pero hay vacíos relevantes.
- **4:** casi todas las afirmaciones centrales se vinculan a fragmentos adecuados.
- **5:** cada afirmación material verificable se vincula con precisión a uno o más fragmentos pertinentes.

### D4. Clasificación conforme al esquema
- **1:** clasificación ausente o incompatible con las categorías.
- **2:** varias etiquetas incorrectas o aplicación inconsistente.
- **3:** categoría principal correcta, con errores secundarios.
- **4:** etiquetas correctas salvo una ambigüedad menor.
- **5:** clasificación correcta, consistente y ajustada a las definiciones operativas.

### D5. Calibración de incertidumbre
- **1:** presenta como seguro lo que la fuente contradice o no permite saber.
- **2:** exagera certeza y no identifica ambigüedades materiales.
- **3:** reconoce alguna limitación, pero deja incertidumbres relevantes sin señalar.
- **4:** distingue adecuadamente hechos, inferencias y vacíos, con alguna omisión menor.
- **5:** calibra con precisión; explicita ambigüedades, límites y datos insuficientes sin especular.

## 4. Resultado primario y regla de agregación propuesta

**Propuesta para revisión:** resultado primario = media simple de D1–D5 por entrega, solo si las cinco dimensiones son evaluables. Conservar y reportar también cada dimensión por separado. No ponderar dimensiones ni modificar la regla después de observar resultados.

Esta media es un resumen operativo de calidad de la tarea, no una medida de inteligencia general, conciencia, valor humano o autonomía. Si la revisión metodológica considera que las dimensiones no deben agregarse, mantener un resultado primario ordinal único predefinido o rediseñar el protocolo antes de cualquier recolección.

Los casos NO EVALUABLE, datos faltantes y desacuerdos no se imputan silenciosamente. Definir en el prerregistro cómo se tratarán.

## 5. Procedimiento de evaluación ciega

1. Un custodio que no puntúa asigna un ID aleatorio a cada entrega.
2. Oculta condición, nombre de modelo, participante, fecha, metadatos de interfaz y cualquier identificador no necesario.
3. Entrega a cada evaluador el mismo texto fuente, la entrega y el esquema de categorías.
4. Dos evaluadores califican de forma independiente y no conversan sobre casos antes de cerrar sus puntuaciones.
5. Cada puntuación debe incluir una justificación breve basada en evidencia de la fuente/entrega.
6. Registrar si el evaluador cree haber inferido la condición, sin cambiar su puntuación.
7. Congelar puntuaciones originales antes de adjudicar discrepancias.

El cegamiento puede ser imperfecto si el estilo de salida revela la condición. Ese riesgo debe medirse y declararse, no ocultarse.

## 6. Calibración previa con casos sintéticos

Antes de cualquier estudio, preparar un conjunto de entrenamiento sintético que cubra:
- respuesta exacta y completa;
- respuesta correcta pero incompleta;
- error factual central;
- afirmación plausible no respaldada;
- clasificación ambigua;
- incertidumbre bien calibrada;
- referencia a fragmento irrelevante;
- salida parcialmente ilegible o incompleta.

Los ejemplos deben ser creados para calibrar el instrumento, no presentados como datos humanos ni como evidencia de superioridad de un brazo. Mantener por separado:
- guía de entrenamiento;
- conjunto de calibración;
- conjunto de ensayo técnico reservado.

No reutilizar los mismos ejemplos para entrenar y luego declarar validación independiente de la rúbrica.

## 7. Concordancia entre evaluadores

**Propuesta de análisis, pendiente de aprobación estadística:**
- reportar acuerdo exacto y acuerdo dentro de un punto para cada dimensión;
- estimar kappa ponderado para puntuaciones ordinales, por dimensión y para el resultado global si aplica;
- informar intervalos de incertidumbre y distribución de puntuaciones;
- presentar matriz de confusión por dimensión;
- no depender de un único umbral universal de kappa.

Antes del piloto, el responsable estadístico debe definir el criterio de calibración aceptable y justificarlo para el uso previsto. Si la concordancia es insuficiente, revisar definiciones y ejemplos, volver a entrenar evaluadores y repetir la calibración con un conjunto nuevo. No resolver baja concordancia mediante consenso posterior y luego reportarla como acuerdo independiente.

Las puntuaciones originales de ambos evaluadores se conservan. Si se requiere una puntuación final adjudicada, un tercer evaluador resuelve discrepancias usando reglas escritas; el análisis de concordancia se calcula con las puntuaciones previas a adjudicación.

## 8. Ejemplos sintéticos ilustrativos

Los siguientes ejemplos son inventados para enseñar el uso de la rúbrica. No son resultados de CEUNIA ni datos de participantes.

**Fuente sintética:** “El consejo aprobó por mayoría el presupuesto anual. La propuesta recibió siete votos a favor y dos en contra. La sesión no trató el calendario de obras.”

**Entrega A:** “El consejo aprobó el presupuesto por siete votos a favor y dos en contra. El texto no informa un calendario de obras.”  
Puntuación orientativa: D1=5, D2=5, D3 depende de que incluya referencias verificables; D4 depende de la etiqueta asignada; D5=5. No asignar puntuación final sin ver la entrega completa y las referencias.

**Entrega B:** “El consejo aprobó por unanimidad el presupuesto y comenzará las obras en enero.”  
Puntuación orientativa: D1=1 por contradicción con la votación y afirmación inventada; D5=1 por certeza injustificada. Otras dimensiones se califican por separado.

**Entrega C:** “El consejo aprobó el presupuesto. No se especifica el calendario de obras.”  
Puntuación orientativa: puede ser exacta, pero la cobertura y trazabilidad dependen de la rúbrica y de las referencias entregadas. No premiar concisión si omite información central como el resultado de la votación.

## 9. Registro mínimo por evaluación

Registrar en un archivo estructurado:
- study_id y rubric_version;
- task_id seudónimo;
- evaluator_id seudónimo;
- blinded_output_id;
- dimensión y puntuación;
- justificación breve;
- marca NO EVALUABLE y motivo, si aplica;
- hora de evaluación con zona horaria;
- si cree haber inferido la condición;
- versión de guía y conjunto de calibración.

No incluir nombres, correos, voz, imagen, ubicación ni datos sensibles. Mantener la tabla de correspondencia de IDs separada y con acceso restringido, si llegara a ser necesaria y autorizada.

## 10. Control de versiones y criterios de congelamiento

La rúbrica solo puede congelarse cuando:
- [ ] definiciones y categorías de clasificación estén cerradas;
- [ ] los ejemplos sintéticos cubran los errores relevantes;
- [ ] evaluadores completen calibración;
- [ ] concordancia alcance el criterio justificado previamente;
- [ ] la regla de agregación y datos no evaluables esté aprobada;
- [ ] el responsable estadístico apruebe el plan de análisis;
- [ ] el protocolo y la rúbrica tengan versión y hash registrados.

Cualquier cambio posterior requiere nueva versión, motivo, fecha y evaluación de si afecta comparabilidad. No cambiar la rúbrica durante la recolección para mejorar retrospectivamente un resultado.

## 11. Límites

La rúbrica evalúa productos concretos en una tarea concreta. No mide inteligencia general, conciencia subjetiva, creatividad universal, valor de una persona, autonomía general ni beneficio social. Un resultado favorable en textos públicos no se extrapola a otros dominios.

**Estado final:** PROPUESTA v0.1 PARA CALIBRACIÓN. No autorizada para estudio humano.


## 12. Calibrador automático de concordancia Ω11

Se incorpora `ceunia/omega11_calibration.py` como herramienta técnica para verificar el cálculo y el reporte antes de calibrar evaluadores reales. El generador crea casos y puntuaciones **sintéticos deterministas**; no simula ni valida la fiabilidad de personas.

Por dimensión informa:
- cantidad de casos y pares puntuados por ambos evaluadores;
- faltantes de cada evaluador, incluyendo NO EVALUABLE como dato ausente y no como categoría ordinal;
- acuerdo exacto y acuerdo dentro de un punto;
- kappa de Cohen ponderado cuadráticamente, con matriz de confusión 1–5;
- casos que requieren revisión por faltantes o diferencias superiores a un punto.

Si el desacuerdo esperado es cero, kappa se informa como `null` con motivo explícito, no como cero ni como uno. No se aplica un umbral automático: el criterio aceptable debe justificarse y quedar preregistrado. Las puntuaciones originales no se modifican ni se adjudican por el calibrador.

La ejecución de CI genera el artefacto `ceunia-omega11-rubric-calibration-synthetic-report`. Su etiqueta es `SYNTHETIC_PIPELINE_CHECK_NOT_HUMAN_RATER_VALIDATION`. Este resultado solo prueba el funcionamiento del código y del flujo de reporte. **No constituye validación psicométrica, concordancia humana, evidencia del piloto, ni fundamento para cambiar autonomía.**


## 13. Dataset de puntuaciones y protección de identidad

El registro estructurado propuesto está definido en `schemas/omega11_evaluation_record.schema.json`; su separación de dominios y reglas de minimización se describen en `docs/CEUNIA_OMEGA11_ESQUEMA_DATOS_MINIMOS.md`.

La evaluación ciega no debe contener condición experimental, nombre, correo, identificadores directos, datos sensibles ni comentarios libres. Las justificaciones narrativas se sustituyen inicialmente por códigos de motivo y referencias opacas a fragmentos. La condición y la asignación se conservan separadas hasta cerrar las puntuaciones independientes. Los identificadores son seudónimos, no garantía de anonimato.

La aprobación legal/ética, los responsables, accesos, retención y eliminación siguen pendientes. No se ha autorizado la captura de datos humanos.
