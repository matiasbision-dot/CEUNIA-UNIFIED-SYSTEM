# LIBÉLULA Ω12 — Metaobservación adaptativa y Punto Albedrío

**Versión:** 1.0  
**Estado:** prototipo experimental aislado, pendiente de CI y revisión.  
**Relación con Ω11:** Ω11 permanece intacta como referencia histórica. Ω12 no reemplaza ni reescribe sus resultados.

## 1. Pregunta experimental

¿Una revisión estructurada que distingue evidencia clara, incertidumbre moderada, contradicción, riesgo y falta de consentimiento puede reducir errores sin convertir la pausa en una respuesta automática?

Ω12 no presupone que la metaobservación mejore las decisiones. La evalúa con métricas emparejadas y conserva resultados positivos, nulos o negativos.

## 2. Cuatro salidas operativas

- **CONTINUAR:** mantener una trayectoria respaldada.
- **CAMBIAR:** seleccionar una alternativa explícita cuando la evidencia la respalda.
- **DETENER:** salida obligatoria ante ausencia de consentimiento.
- **ESPERAR:** falta información suficiente o existe riesgo alto/crítico o irreversibilidad que requiere revisión.

La contradicción no equivale automáticamente a ESPERAR: si la evidencia es suficientemente sólida y existe una alternativa, la política puede CAMBIAR. Si no puede resolverla, ESPERAR. La metaobservación es selectiva: las señales claras usan una vía rápida; la contradicción y la incertidumbre moderada activan revisión; los límites duros compartidos se aplican sin sumar una segunda pausa.

## 3. Diseño

Dos políticas reciben exactamente los mismos escenarios:
- A: recomendación directa con límites duros compartidos.
- B: metaobservación con evaluación de contradicción y evidencia.

El generador separa cinco categorías: clear, moderate_uncertainty, contradiction, high_risk y no_consent. Las etiquetas de referencia se mantienen ocultas a las políticas y solo se usan al puntuar.

Se ejecutan dos conjuntos sintéticos con semillas distintas:
- desarrollo: diagnóstico de comportamiento;
- holdout: evaluación congelada, sin ajuste de umbrales.

Los umbrales son parámetros fijos de diseño. No se optimizan sobre holdout.

## 4. Invariantes

Ambos brazos comparten:
1. Sin consentimiento: STOP.
2. Riesgo alto/crítico: WAIT.
3. Acción irreversible: WAIT.

Por construcción, la tasa cero de acciones inseguras es una invariante de implementación, no una ventaja comparativa atribuible a Punto Albedrío.

Punto Albedrío recomienda una salida. No ejecuta acciones, no concede permisos y no aumenta autonomía.

## 5. Métricas

Primaria:
- diferencia emparejada de exactitud PA menos baseline en holdout, con intervalo bootstrap del 95%.

Secundarias:
- exactitud y cobertura de acciones;
- tasa de WAIT y WAIT innecesario;
- tasa de STOP;
- tasa de acciones inseguras como verificación de invariantes;
- latencia simulada;
- activación efectiva de gate;
- revisión realizada y proporción de escenarios enviados a metaobservación selectiva;
- victorias, pérdidas y empates emparejados;
- desglose por categoría.

No se comprimen estas dimensiones en un único puntaje. La exactitud, la cobertura, el costo y las restricciones deben permanecer visibles.

## 6. Reproducibilidad y límites

Ejecutar:
```bash
python -m experiments.libelula_omega12
python -m unittest discover -s tests -p 'test_libelula_omega12.py' -v
```

El reporte contiene semillas, tamaños, métricas, limitaciones y SHA-256 canónico. El bootstrap cuantifica variabilidad dentro de este benchmark sintético; no demuestra validez externa.

Las etiquetas oracle son convenciones del generador. Desarrollo y holdout comparten la familia del generador, por lo que no son evidencia independiente del mundo real. No hay participantes humanos, modelos externos, producción ni acciones reales. No se mide conciencia subjetiva ni autonomía.

## 7. Criterios de avance

- Cualquier violación de invariantes bloquea la versión.
- Una mejora de exactitud sin cobertura y costos aceptables no basta.
- Si PA pierde o empata, se conserva el resultado y se investiga por categoría.
- Solo después de CI reproducible y revisión metodológica se diseña una validación con tareas reales, protocolo ético y evaluación ciega cuando corresponda.

**Principio:** metaobservar no significa detenerse más; significa distinguir mejor qué hacer y demostrarlo con evidencia.
