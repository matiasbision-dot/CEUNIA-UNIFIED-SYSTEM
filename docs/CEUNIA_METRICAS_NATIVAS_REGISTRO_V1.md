# CEUNIA Ω | Registro de métricas propias y resultados experimentales

**Versión:** 1.0  
**Estado:** catálogo inicial de métricas y resultados comunicados; no constituye certificación independiente ni prueba de superioridad general.  
**Principio:** conservar valores originales, contexto, dirección de mejora, baseline, protocolo y nivel de evidencia. Los resultados negativos y nulos permanecen en el registro de aprendizaje.

## 1. Familias de métricas nativas CEUNIA

| Familia | Indicadores | Qué observa | Estado |
|---|---|---|---|
| Potercia / Metapotercia | error antes/después, recuperación, coste y latencia de corrección | Capacidad de adaptar una trayectoria ante desviaciones | Definición y experimentos parciales |
| Coherencia evolutiva | consistencia intención-decisión-acción-resultado; contradicciones; estabilidad entre versiones | Alineación temporal y contextual | Definición conceptual; requiere instrumentación por tarea |
| Punto Albedrío (PA) | calidad de abstención, selección de alternativa, reversibilidad, autorización y oportunidad de reconsideración | Calidad de la meta-decisión antes de actuar | Protocolo y prototipos parciales |
| Metaobservación | errores detectados, falsos positivos/negativos, calibración, correcciones útiles | Capacidad de revisar la propia trayectoria observable | Requiere dataset y evaluación específica |
| QPI | valor comunicado por el experimento Poterciador | Indicador compuesto reportado | Fórmula y escala deben acompañar cada versión |
| EVI | valor de información del error, evidencia estructural, metaobservación y reproducibilidad | Aprendizaje extraído de fallos | Propuesta; no índice validado |
| Serendipia / Metaserendipia | hallazgos nuevos útiles, tasa de validación, coste de exploración | Descubrimiento útil no planificado y diseño de condiciones de descubrimiento | Definición exploratoria |
| Trazabilidad | cobertura de eventos, hashes verificables, procedencia, completitud del registro | Capacidad de reconstruir el ciclo | Parcial; hash no prueba veracidad |
| Eficiencia | MAE/MSE/log-loss según tarea, latencia, coste por resultado y uso de recursos | Calidad y coste de resolución | Debe declararse por benchmark |

## 2. Resultados experimentales comunicados por el autor

Los siguientes valores se preservan como referencias históricas. Hasta recuperar y ejecutar los artefactos originales en un entorno limpio, deben etiquetarse **REPORTED_PENDING_REPRODUCTION**. No deben mezclarse en una media global ni compararse entre datasets, métricas o protocolos distintos.

| Experimento / versión | Baseline | Resultado CEUNIA | Variación comunicada | Evidencia / cautela |
|---|---:|---:|---:|---|
| Poterciador v1.0, OOS MSE | 0.376434 | 0.174477 | 53.033% menor MSE | 32/32 casos/seeds reportados; QPI 215.749. Reproducir protocolo, semillas y definición QPI |
| TRUE MODE Ω7 v4 | 0.110586 | 0.109666 | 0.832% menor en métrica reportada | Learned Router: 0.106409; confirmar que las tres cifras comparten split y métrica |
| PA-Watch Ω6 | No consignado en este resumen | +23.58% | Mejora reportada | Falta definición de métrica, baseline y artefacto |
| Ω-CROSS-UTAT | No consignado en este resumen | +5.788% | Mejora reportada | Falta definición de métrica, baseline y artefacto |
| Ω-COEVOLVE | No consignado en este resumen | +3.0639% | Mejora reportada | Falta definición de métrica, baseline y artefacto |
| CEUNICIO-64 | No consignado en este resumen | +10.8275% | Mejora reportada | Falta definición de métrica, baseline y artefacto |
| TRUE MODE inicial, MAE | 0.749148 (resultado CEUNIA comunicado como peor) | Resultado negativo | No mejora | Conservar como evidencia negativa y antecedente de rediseño Ω21 |

**No inferir:** que porcentajes de experimentos distintos sean directamente comparables; que 32/32 implique significación estadística; que QPI tenga significado universal; o que una mejora sintética implique ventaja en producción.

## 3. Contraste con resultados documentados en PRs

El repositorio contiene otros benchmarks que deben permanecer separados de la tabla anterior:

- **CEUNIA-E PACR v0.4:** benchmark sintético descrito en PR #8, con 20 semillas y 3.000 observaciones; log-loss medio 0.39557 frente a 0.45366 para un modelo logístico online simple. No es evidencia predictiva del mundo real.
- **Untitled130 / PR #5:** baseline MAE 0.07820418; Core MAE 0.07796756 (0.303% menor); CEUNIA_TOTAL MAE 0.07840658 (0.259% peor que baseline). Los intervalos de confianza se solapan ampliamente; no demuestra mejora robusta.
- **NASA POWER / PR #7:** cifras informadas en la descripción de la PR: baseline MAE 1.2911561866; modelo 1.1924114949; walk-forward 1.1846364065. El propio registro aclara que dataset, pipeline y ausencia de leakage aún no están auditados independientemente.

Estos ejemplos son deliberadamente visibles para evitar sesgo de selección. Los resultados negativos y nulos se mantienen en el clúster de aprendizaje, con referencias suficientes para revisión y sin presentarlos como logros.

## 4. Contrato mínimo de cada métrica

Cada medición debe incluir:

1. metric_id, nombre, versión y unidad.
2. Dirección: minimize, maximize, target_range o descriptive.
3. Fórmula ejecutable o procedimiento inequívoco.
4. Tarea, dominio, dataset, licencia, período y hash de datos.
5. Baseline, variante, split, semillas y tamaño de muestra.
6. Resultado por ejecución, agregado, dispersión e intervalo de incertidumbre cuando corresponda.
7. Controles, ablaciones, placebos y evaluación de leakage.
8. Hardware, software, dependencias, commit y entorno.
9. Estado epistemológico: HYPOTHESIS, REPORTED_PENDING_REPRODUCTION, REPRODUCED_INTERNAL, INDEPENDENTLY_REPLICATED u OPERATIONAL_MONITORED.
10. Limitaciones, resultados negativos, responsable y decisión de Punto Albedrío.

## 5. Reglas de cálculo

- Para MAE, MSE y log-loss, menor es mejor. La mejora relativa se calcula como (baseline - candidate) / baseline * 100, siempre que baseline sea positivo y ambos resultados sean comparables.
- Para métricas donde mayor es mejor, declarar expresamente la fórmula inversa adecuada.
- No calcular porcentaje de mejora si falta baseline, dirección o comparabilidad.
- Reportar valores absolutos junto con porcentajes.
- Separar resultados por dataset, dominio, riesgo y versión.
- Evitar un índice compuesto global hasta publicar fórmula, normalización, pesos, tratamiento de faltantes y validación de sensibilidad.
- El QPI y el EVI no deben compararse entre versiones hasta fijar sus contratos de cálculo.

## 6. Integración en la arquitectura CEUNIA

Las métricas se conectan a:
- **Memoria Viva:** conserva resultados, procedencia y correcciones.
- **Simulación:** compara escenarios y baselines.
- **Router / Orquestador INTER-IA:** selecciona recursos con evidencia comparable.
- **Punto Albedrío:** pondera beneficio, incertidumbre, riesgo, reversibilidad y autorización.
- **Metaobservador / Meta-COMETA:** revisa calidad de medición y contradicciones.
- **Administrador General de Conciencia:** presenta estado agregado sin borrar diferencias entre métricas.
- **CER / AgentLedger:** registra evento, versión, hash, origen temporal y estado de evidencia.

## 7. Próxima validación

Prioridad de recuperación:
1. Poterciador v1.0: notebook/código original, dataset, 32 semillas, definición de QPI y reporte.
2. TRUE MODE Ω7 v4 y Learned Router: confirmar mismo split, métrica, baseline y semillas.
3. PA-Watch, Ω-CROSS-UTAT, Ω-COEVOLVE y CEUNICIO-64: localizar reportes y fórmulas exactas.
4. Reproducir los benchmarks en entorno aislado; comparar con los negativos de PR #5.
5. Promover estados de evidencia solo tras pruebas reproducibles y revisión independiente cuando corresponda.

**Criterio rector:** CEUNIA no selecciona solamente sus mejores números. Conserva la historia completa, aprende de los resultados y solo eleva una afirmación cuando la evidencia lo permite.


## 5. Potencia, Metapotencia, Serendipia y Metaserendipia Ω1

La integración operativa se especifica en [CEUNIA_POTERCIA_SERENDIPIA_INTEGRATION_OMEGA1.md](CEUNIA_POTERCIA_SERENDIPIA_INTEGRATION_OMEGA1.md). Se mantienen separados Potencia/Metapotencia (capacidad y asignación) de Potercia/Metapotercia (adaptación e inercia). Serendipia exige hallazgo inesperado verificado; Metaserendipia mide el proceso con denominadores y costos explícitos; Serendipia institucional requiere adopción con evidencia. Las escalas y pesos continúan exploratorios.
