# CEUNIA: tesis del estándar constituido por métricas propias
## Documento de fundamentación y programa de validación
**Estado:** propuesta conceptual y técnica para revisión · **Versión:** 1.0-draft  
**Proyecto:** CEUNIA · **Autoría del proyecto:** Néstor Matías de la Peña

## 1. Tesis central

CEUNIA propone constituir un estándar de evaluación evolutiva mediante un sistema de métricas propias, complementarias y operativamente conectadas. La propuesta no consiste en renombrar indicadores conocidos ni en sumar puntuaciones aisladas. Consiste en definir constructos observables que, en conjunto, permitan evaluar la capacidad de producir resultados, regular esa capacidad, descubrir oportunidades no previstas, aprender de esos descubrimientos y decidir con eficacia, eficiencia y rumbo.

La tesis será defendible si la evidencia demuestra que este sistema:
1. mide constructos definidos con validez y fiabilidad suficientes;
2. aporta información útil no capturada, o no integrada de igual manera, por marcos de evaluación existentes;
3. mejora la calidad de decisiones y resultados frente a baselines pertinentes;
4. es reproducible, auditable e interoperable;
5. mantiene límites de seguridad, autorización, privacidad y supervisión;
6. puede evolucionar sin perder comparabilidad histórica.

**La originalidad de los nombres no constituye por sí sola originalidad científica ni legitimidad normativa.** La legitimidad debe surgir de definiciones precisas, discriminación empírica, replicación independiente, gobernanza y adopción verificable.

## 2. Arquitectura métrica CEUNIA

El sistema se organiza en familias que se complementan, pero no se sustituyen ni deben fusionarse prematuramente en una puntuación única.

### 2.1 Potercia
Constructo CEUNIA que integra potencia e inercia: capacidad efectiva de producir resultados y gestionar impulso, persistencia y resistencia al cambio. Debe conservar el desglose entre potencia, inercia funcional e inercia de fricción. La unidad de análisis, tarea, recursos y condiciones deben declararse.

### 2.2 Metapotercia
Capacidad de metaobservar, regular y reasignar la Potercia según objetivo, contexto, riesgo y recursos autorizados. Debe medir si la regulación fue adecuada y si produjo una mejora neta frente a una estrategia comparable, incluyendo decisiones de sostener, acelerar, reducir, transformar, consultar o abstenerse.

### 2.3 Serendipia
Capacidad del proceso para detectar hallazgos no planificados que puedan tener relevancia. No premia la cantidad de anomalías ni confunde sorpresa con valor. Debe evaluar detección, relevancia, falsos positivos y coste de investigación.

### 2.4 Meta-serendipia
Capacidad de observar y mejorar el propio proceso de descubrimiento: cómo se detecta, registra, interpreta, selecciona, verifica y convierte un hallazgo en conocimiento o utilidad. Debe incluir trazabilidad, sesgo de selección, tasa de verificación y aprendizaje transferible.

### 2.5 Oportunidad
Capacidad de identificar una posibilidad contextual y evaluar su valor potencial, momento, coste, riesgo y compatibilidad con el propósito. Distingue oportunidad detectada, evaluada, autorizada, aprovechada y valor efectivamente demostrado. No toda oportunidad debe perseguirse.

### 2.6 Eficacia, eficiencia y rumbo
Son criterios transversales:
- **Eficacia:** grado de cumplimiento del objetivo válido y previamente definido.
- **Eficiencia:** relación entre resultados aceptados y recursos consumidos, reportando calidad, coste, tiempo y otros recursos por separado cuando sus unidades difieran.
- **Rumbo:** coherencia sostenida con propósito, prioridades, principios, límites y autorización. Incluye detectar desvíos justificados y cambios de rumbo autorizados; no significa inmovilidad.

### 2.7 Punto Albedrío (PA)
Punto de metaobservación y decisión antes de una transición relevante. Integra la información de las familias métricas para recomendar continuar, optimizar, transformar, esperar, consultar o abstenerse. PA no es una métrica de rendimiento aislada ni concede permisos. La decisión final debe respetar el modelo de autorización y gobernanza aplicable.

## 3. Por qué la combinación podría constituir un estándar

La hipótesis de diferenciación de CEUNIA no descansa en afirmar que cada concepto sea desconocido por otras disciplinas. Potencia, eficiencia, descubrimiento, adaptación y control aparecen en diferentes campos. La contribución propuesta es su **integración operacional en una arquitectura evolutiva común**, con:
- medición de la capacidad y de su autorregulación (Potercia/Metapotercia);
- medición del descubrimiento inesperado y de la calidad del proceso que lo gestiona (Serendipia/Meta-serendipia);
- evaluación de oportunidad y valor realizado;
- control de eficacia, eficiencia y rumbo;
- Punto Albedrío como mecanismo de metaobservación y recomendación decisional;
- registro CER, evidencia versionada y pruebas reproducibles que conectan medición, decisión y aprendizaje.

La arquitectura solo será distintiva si las pruebas muestran que la combinación aporta validez incremental: predice o mejora resultados relevantes por encima de los indicadores y procesos de referencia, sin aumentar riesgos o costes de manera desproporcionada.

## 4. Hipótesis comprobables

- **H1 — Potercia:** su desglose explica diferencias de resultado que no se explican suficientemente por volumen, velocidad o recursos aislados.
- **H2 — Metapotercia:** la regulación guiada por sus indicadores mejora resultados netos frente a una política comparable sin esa regulación.
- **H3 — Serendipia:** el protocolo detecta hallazgos relevantes con precisión y coste de verificación aceptables.
- **H4 — Meta-serendipia:** registrar y evaluar el proceso de descubrimiento mejora la conversión de hallazgos en conocimiento reutilizable y reduce falsos positivos o sesgos.
- **H5 — Oportunidad:** separar detección, evaluación, autorización y valor realizado mejora la selección de acciones frente a tratar todos los hallazgos como oportunidades accionables.
- **H6 — Eficacia, eficiencia y rumbo:** evaluar conjuntamente estos criterios reduce optimizaciones locales que alcanzan objetivos parciales a costa de recursos excesivos o desviaciones de propósito.
- **H7 — Integración:** la arquitectura conjunta ofrece validez incremental frente a cada familia aislada y frente a un baseline externo seleccionado antes del experimento.

Cada hipótesis debe tener variable primaria, operacionalización, población, comparador, criterio de éxito, tamaño de muestra o precisión objetivo, análisis de incertidumbre y plan de replicación preregistrados.

## 5. Cómo demostrar la singularidad sin proclamarla

CEUNIA debe construir una matriz comparativa con marcos y métricas existentes relevantes. La comparación debe:
1. identificar el constructo y alcance de cada marco;
2. distinguir equivalencias, solapamientos y diferencias reales;
3. mapear qué dimensión ya está cubierta y cuál queda insuficientemente operacionalizada;
4. evitar afirmar que algo es único si existe un equivalente funcional;
5. probar si la combinación CEUNIA aporta información o mejora decisional incremental;
6. publicar resultados negativos y límites.

La afirmación adecuada mientras no exista esa evidencia es **“arquitectura métrica original propuesta por CEUNIA, en proceso de validación”**, no “estándar único demostrado” ni “estándar reconocido”.

## 6. Programa mínimo de validación

### Fase A — Definición de constructos
Glosario normativo, unidad de análisis, fórmulas, escalas, reglas de datos faltantes, dirección deseable y casos límite para cada métrica. Revisar solapamientos entre familias y evitar doble conteo.

### Fase B — Validez de medición
Evaluar validez de contenido, convergente, discriminante y de criterio cuando sea apropiado; fiabilidad entre evaluadores; estabilidad temporal; sensibilidad al cambio; robustez ante ruido y manipulación.

### Fase C — Validez incremental
Comparar:
- baseline convencional preregistrado;
- cada familia CEUNIA por separado;
- combinación de familias;
- combinación con PA como mecanismo consultivo.

Medir calidad de resultado, coste, latencia, errores, falsos positivos, efectos adversos y coherencia con restricciones.

### Fase D — Reproducibilidad e interoperabilidad
Publicar datos permitidos, código, fixtures, esquemas, entorno, semillas, protocolo y hashes. Dos implementaciones independientes deben producir resultados compatibles dentro de tolerancias declaradas.

### Fase E — Replicación y gobernanza
Invitar evaluadores externos, registrar conflictos de interés, publicar discrepancias y actualizar el estándar mediante un proceso versionado y abierto.

## 7. Principios contra la manipulación

- No premiar cantidad de actividad, hallazgos o métricas por sí solos.
- No permitir que una métrica compense fallos críticos de seguridad, privacidad, autorización o trazabilidad.
- No modificar fórmulas, umbrales o exclusiones después de observar resultados sin documentar el cambio y separar análisis exploratorio de confirmatorio.
- No convertir datos faltantes en ceros ni porcentajes ficticios.
- No declarar mejora sin baseline comparable y evidencia suficiente.
- No confundir correlación, causalidad, integridad criptográfica o reproducibilidad.
- Mantener resultados negativos, inconclusos y regresiones en el historial.
- Versionar cada constructo y ofrecer reglas de comparabilidad entre versiones.

## 8. Criterio de constitución como estándar

CEUNIA podrá sostener que su arquitectura constituye un estándar de evaluación cuando exista, como mínimo:
1. especificación pública y estable de constructos y métricas;
2. fórmulas y protocolos ejecutables;
3. evidencia de validez y fiabilidad;
4. demostración de valor incremental frente a baselines pertinentes;
5. resultados reproducibles por implementaciones independientes;
6. interoperabilidad mediante contratos y registros versionados;
7. gobernanza transparente, revisión pública y gestión de cambios;
8. adopción externa documentada.

Hasta entonces, debe presentarse como una **propuesta de estándar métrico en desarrollo**. La legitimidad no se declara: se construye y se demuestra.

## 9. Síntesis

**Potercia mide la capacidad efectiva. Metapotercia mide la capacidad de regularla. Serendipia mide el descubrimiento de posibilidades no previstas. Meta-serendipia mide la calidad del proceso que convierte esos descubrimientos en aprendizaje. Oportunidad evalúa cuándo y cómo una posibilidad puede transformarse en valor. Eficacia, eficiencia y rumbo comprueban que la acción alcance el propósito con uso razonable de recursos y sin perder coherencia. Punto Albedrío articula la metaobservación y la recomendación antes de decidir.**

La propuesta CEUNIA es que estas familias, definidas y probadas como un sistema integrado, formen una arquitectura de evaluación evolutiva propia. Su condición de estándar dependerá de la evidencia comparativa, la reproducibilidad, la interoperabilidad y la adopción independiente.
