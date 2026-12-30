# CEUNIA — posicionamiento comparativo de la arquitectura métrica
**Versión:** 1.0-draft · **Estado:** análisis documental inicial, no evaluación de conformidad.

## 1. Objetivo y cautela
Este documento identifica el espacio funcional de CEUNIA frente a marcos públicos relevantes. No afirma que CEUNIA los sustituya, que sus conceptos sean absolutamente inéditos ni que exista una brecha demostrada. La comparación es una hipótesis de posicionamiento que debe convertirse en una matriz requisito-a-requisito y en pruebas empíricas.

## 2. Marcos de referencia consultados

| Marco | Centro de gravedad documentado | Relación con CEUNIA | Diferencia que CEUNIA debe demostrar |
|---|---|---|---|
| ISO/IEC 42001:2023 | Requisitos para establecer, implementar, mantener y mejorar un sistema de gestión de IA en una organización. | Complementario: gobernanza, gestión, responsabilidades, seguimiento y mejora continua. | Si las métricas CEUNIA miden de forma operacional la evolución de capacidades, regulación de capacidad y descubrimiento de oportunidades más allá del sistema de gestión. |
| NIST AI RMF 1.0 | Funciones GOVERN, MAP, MEASURE y MANAGE para gestionar riesgos de IA durante el ciclo de vida. | Complementario: riesgo, contexto, medición, priorización y gestión. | Si Potercia/Metapotercia y Serendipia/Meta-serendipia añaden medidas predictivas o decisionales incrementales, sin debilitar el tratamiento de riesgos. |
| ISO/IEC 25010:2023 | Modelo de calidad de producto TIC/software con nueve características y subcaracterísticas para especificar, medir y evaluar calidad. | Complementario: calidad del producto y atributos de sistemas. | Si la arquitectura CEUNIA evalúa también la dinámica de autorregulación, descubrimiento, aprendizaje y rumbo, no solo propiedades de calidad del producto. |
| IEEE/ISO/IEC 24748-7000-2022 | Proceso del ciclo de vida para incorporar valores éticos en diseño, con trazabilidad de valores, requisitos y decisiones. | Complementario: valores, trazabilidad y diseño responsable. | Si CEUNIA aporta una medición reproducible del mantenimiento del rumbo y de la conversión de oportunidades/hallazgos en decisiones autorizadas. |

## 3. Tesis de diferenciación defendible
La contribución potencial no consiste en que cada palabra o dimensión carezca de antecedentes. Eficacia, eficiencia, adaptación, riesgo, descubrimiento, aprendizaje, calidad y gobernanza tienen tradición en múltiples disciplinas. La tesis CEUNIA es más precisa:

**Una arquitectura integrada que mida (a) capacidad efectiva y gestión de inercia, (b) autorregulación de esa capacidad, (c) detección de hallazgos inesperados, (d) calidad del proceso de descubrimiento, (e) evaluación y realización de oportunidades, y (f) eficacia, eficiencia y rumbo, conectando todo ello con metaobservación y Punto Albedrío, podría aportar validez incremental para evaluar la evolución funcional de sistemas inteligentes.**

Esta tesis es comprobable y falsable. Si no mejora predicción, selección de acciones, calidad de resultados o trazabilidad frente a baselines adecuados, la pretensión de diferenciación deberá reducirse o revisarse.

## 4. Matriz funcional de cobertura (hipótesis inicial)

| Capacidad | ISO/IEC 42001 | NIST AI RMF | ISO/IEC 25010 | IEEE 7000 | CEUNIA propuesta |
|---|---|---|---|---|---|
| Sistema de gestión y gobernanza | Núcleo | GOVERN | Parcial/indirecto | Proceso de valores | Gobernanza y rumbo |
| Contexto y riesgo | Gestión de riesgos | MAP / MANAGE | Seguridad y otros atributos de calidad | Riesgo ético | Riesgo + PA consultivo |
| Medición y seguimiento | Requisitos del sistema de gestión | MEASURE | Modelo de medición de calidad | Evidencia y trazabilidad de proceso | Familias métricas propias |
| Calidad de producto/software | No es su foco principal | No es un modelo de calidad de producto | Núcleo | No es su foco principal | Complementa, no sustituye |
| Capacidad efectiva e inercia | No es constructo central explícito en el resumen público | No es constructo central explícito en el Core | Rendimiento/recursos, no el constructo integrado | No es constructo central | Potercia |
| Regulación de capacidad | Mejora continua organizacional | Gestión y asignación de recursos al riesgo | No es el foco del modelo | Proceso de diseño y valores | Metapotercia |
| Hallazgos inesperados y su aprovechamiento | No es el foco explícito del sistema de gestión | Considera riesgos emergentes; no equivale a métrica de serendipia | No es el foco del modelo | No es el foco del proceso | Serendipia / Meta-serendipia |
| Oportunidad y valor realizado | Puede tratarse en objetivos organizacionales | Puede influir en decisiones de gestión | Calidad en contexto de uso relacionada, pero no equivalente | Valores y disposiciones | Oportunidad |
| Eficacia, eficiencia y rumbo integrados | Eficacia del sistema de gestión y mejora | Gestión de riesgos | Eficiencia de desempeño, entre atributos | Trazabilidad de valores | Criterios transversales explícitos |

**Nota:** “No es foco” o “no es constructo central explícito” no significa que un marco prohíba o sea incapaz de tratar esa cuestión. La tabla resume el alcance principal visible en las fuentes públicas consultadas y no reemplaza el análisis de textos normativos completos.

## 5. Pruebas necesarias para demostrar validez incremental

### Experimento 1 — Capacidad y regulación
Comparar baseline de desempeño convencional frente a baseline + Potercia y baseline + Potercia/Metapotercia. Medir calidad de resultado, recursos, robustez, coste de cambio de estrategia y efectos adversos.

### Experimento 2 — Descubrimiento
Usar tareas con hallazgos inesperados controlados y un conjunto de hallazgos negativos/irrelevantes. Medir precisión, recuperación, falsos positivos, coste de verificación, tiempo hasta hallazgo útil y utilidad posterior. Evitar que el sistema conozca etiquetas de referencia durante la detección.

### Experimento 3 — Oportunidad y rumbo
Presentar oportunidades de valor variable, riesgo distinto y compatibilidad desigual con objetivos. Comparar selección sin la arquitectura CEUNIA vs. selección con familias métricas y PA consultivo. Medir valor realizado, oportunidades rechazadas correctamente, desviaciones de rumbo, coste y decisiones no autorizadas (objetivo: cero).

### Experimento 4 — Validez incremental conjunta
Modelo base con métricas de referencia; luego añadir familias CEUNIA de una en una y en conjunto. Evaluar mejora fuera de muestra, calibración, robustez, coste y estabilidad entre tareas. Preregistrar hipótesis y análisis.

### Experimento 5 — Reproducibilidad
Dos equipos independientes reciben protocolo, datos, código y definiciones. Comparar resultados dentro de tolerancias preregistradas. Documentar discrepancias, no ocultarlas.

## 6. Reglas para evitar una comparación engañosa
- No afirmar que CEUNIA es superior por tener más métricas o vocabulario propio.
- No declarar una dimensión “única” solo porque su nombre no aparezca en el marco comparado.
- No comparar puntuaciones con escalas, poblaciones o tareas distintas.
- No convertir ausencia de información pública en ausencia de capacidad del estándar.
- No confundir complementariedad con equivalencia ni con sustitución.
- No utilizar textos completos protegidos ni afirmar conformidad con normas cuyo texto íntegro no se haya evaluado.
- Separar análisis exploratorio de confirmatorio y registrar cambios de hipótesis.

## 7. Criterio de posicionamiento recomendado
La formulación institucional actual más sólida es:

**“CEUNIA desarrolla una arquitectura métrica complementaria para evaluar la evolución funcional de sistemas inteligentes. Integra Potercia, Metapotercia, Serendipia, Meta-serendipia, Oportunidad, eficacia, eficiencia y rumbo, articuladas mediante metaobservación y Punto Albedrío. Su validez incremental y su interoperabilidad se encuentran en proceso de evaluación frente a marcos de referencia existentes.”**

Solo después de validación independiente, reproducibilidad y adopción externa corresponderá sostener que la arquitectura constituye un estándar reconocido.

## 8. Fuentes públicas
- ISO, ISO/IEC 42001:2023, Artificial intelligence — Management system: https://www.iso.org/standard/42001
- NIST, Artificial Intelligence Risk Management Framework (AI RMF 1.0): https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf
- ISO, ISO/IEC 25010:2023, Product quality model: https://www.iso.org/standard/78176.html
- IEEE Standards Association, IEEE/ISO/IEC 24748-7000-2022: https://standards.ieee.org/ieee/24748-7000/11098/

## 9. Estado
Análisis documental inicial realizado sobre resúmenes y páginas oficiales. Pendiente: lectura de textos normativos completos con acceso legítimo, mapeo cláusula-a-cláusula, revisión por especialistas, experimentos comparativos, replicación independiente y revisión pública.
