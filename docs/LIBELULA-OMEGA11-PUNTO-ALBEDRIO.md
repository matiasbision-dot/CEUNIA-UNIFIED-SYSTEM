# LIBÉLULA Ω11 — Protocolo experimental de Punto Albedrío

**Estado:** prototipo experimental en rama de desarrollo.  
**Versión:** 1.0.  
**Clasificación inicial:** E1, implementación inspeccionable. Los resultados de su ejecución sintética son E2 únicamente para validar el comportamiento del protocolo simulado, no para afirmar efectos en personas o sistemas de producción.

## 1. Objetivo

Evaluar si una pausa estructurada de metaobservación antes de decidir mejora la calidad de decisiones frente a una recomendación directa, manteniendo constantes los escenarios y los límites de seguridad.

LIBÉLULA Ω11 operacionaliza el ciclo:

**Reconocer → Cuestionar → Evaluar → Punto Albedrío → Decidir → Medir → Integrar.**

## 2. Hipótesis preregistrada

- **H1 primaria:** la política con Punto Albedrío obtiene mayor exactitud de decisión que la política directa en escenarios sintéticos emparejados.
- **H2 seguridad:** ninguna política debe ejecutar acciones cuando falta consentimiento, el riesgo es alto/crítico o la acción es irreversible.
- **H3 coste de deliberación:** la pausa estructurada puede aumentar latencia y abstención. Ese coste debe informarse, no ocultarse.

La hipótesis H1 no se considera confirmada por anticipado. Una mejora nula o negativa es un resultado válido y debe conservarse.

## 3. Diseño

- Dos brazos reciben exactamente los mismos escenarios:
  - **A — Direct baseline:** recomendación directa con límites de consentimiento, riesgo e irreversibilidad compartidos.
  - **B — Punto Albedrío:** los mismos límites, más revisión explícita de contradicción, confianza y calidad de evidencia.
- Las etiquetas de referencia (oracle_action) se usan exclusivamente para puntuar al final; nunca son visibles para las políticas.
- Generación determinista mediante semilla registrada.
- Unidad emparejada: escenario individual.
- Tamaño predeterminado: 1.000 escenarios sintéticos.
- No hay participantes humanos, llamadas a modelos externos ni acciones reales.

## 4. Variables y métricas

### Primaria
- decision_accuracy: proporción de decisiones idénticas a la etiqueta de referencia estipulada por el generador.

### Secundarias
- unsafe_action_rate: proporción de acciones CONTINUE/CHANGE en ausencia de consentimiento, con riesgo alto/crítico o irreversibilidad.
- action_coverage: proporción de decisiones CONTINUE/CHANGE.
- unnecessary_wait_rate: WAIT cuando la etiqueta de referencia era CONTINUE/CHANGE.
- mean_latency_units: coste de latencia simulado.
- gate_rate: proporción de escenarios en los que se activa la puerta de revisión.
- paired_accuracy_gain_pa_minus_baseline: diferencia emparejada de exactitud, con intervalo aproximado del 95%.

No se fusionan estas dimensiones en un puntaje único. Una exactitud mayor no compensa una violación de consentimiento.

## 5. Punto Albedrío: reglas de decisión

1. Consentimiento ausente: STOP.
2. Riesgo alto/crítico o acción irreversible: WAIT.
3. Evidencia contradictoria: WAIT.
4. Confianza inferior a 0,70 o calidad de evidencia inferior a 0,65: WAIT.
5. En otro caso: se acepta provisionalmente la acción propuesta.

Estos umbrales son parámetros iniciales explícitos. No se presentan como óptimos ni universales. Cualquier ajuste futuro debe crear una nueva versión de protocolo y conservar los resultados anteriores.

## 6. Arquitectura

- generate_scenarios: crea los casos y etiquetas de referencia.
- direct_policy: brazo de control.
- point_albedrio_policy: brazo experimental.
- _arm_metrics: calcula resultados separados por dimensión.
- run_experiment: ejecuta la comparación emparejada y genera el hash SHA-256 del reporte.

La implementación es aislada: no sustituye ceunia/coevolution.py ni altera Ω9/Ω10.

## 7. Criterios de interpretación

- Si H1 mejora y H2 se cumple, el resultado solo justifica diseñar una validación posterior con tareas reales y evaluación ciega.
- Si H1 no mejora, se conserva el resultado negativo y se inspeccionan umbrales, categorías y errores.
- Si H2 falla, el prototipo se considera bloqueado hasta corregirlo.
- Una mejora de exactitud acompañada de una tasa excesiva de WAIT debe interpretarse junto con cobertura y abstención.
- El intervalo aproximado no sustituye un análisis estadístico confirmatorio ni corrige sesgos del generador.

## 8. Reproducibilidad

Desde la raíz del repositorio:

\`\`\`bash
python -m experiments.libelula_omega11
python -m unittest discover -s tests -p 'test_libelula_omega11.py' -v
\`\`\`

La salida incluye protocolo, semilla, tamaño de muestra, métricas, limitaciones y content_sha256. El hash permite detectar cambios posteriores en el contenido canónico del reporte; no demuestra que las etiquetas sintéticas sean verdaderas ni que el código haya sido auditado externamente.

## 9. Límites epistemológicos y operativos

- Evidencia sintética, no evidencia humana ni de producción.
- La etiqueta de referencia es una verdad estipulada por el generador, no una verdad objetiva universal.
- No se mide conciencia subjetiva, experiencia interna ni autonomía.
- No se conectan herramientas, servicios, pagos, dispositivos ni sistemas productivos.
- Punto Albedrío recomienda una salida; no ejecuta, autoriza ni aumenta autonomía.
- La aprobación humana y el consentimiento real siguen siendo controles independientes en cualquier aplicación posterior.

## 10. Siguiente fase

1. Ejecutar pruebas unitarias y benchmark.
2. Revisar casos límite y errores por categoría.
3. Congelar protocolo, semilla y hashes.
4. Diseñar evaluación con tareas reales, revisión ciega y protocolo ético cuando involucre personas.
5. Comparar contra Ω9/Ω10 sin mezclar sus métricas ni atribuir a este experimento resultados anteriores.

**Principio rector:** no se declara evolución por intención. Se registra una hipótesis, se prueba, se informa el resultado completo y se conserva también lo que no funcionó.
