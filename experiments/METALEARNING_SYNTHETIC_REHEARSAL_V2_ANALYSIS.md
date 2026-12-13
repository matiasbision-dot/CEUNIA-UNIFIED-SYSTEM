# Metaaprendizaje Evolutivo Ω · análisis del ensayo sintético v2

**Estado:** ensayo sintético de mecánica y reproducibilidad. No demuestra eficacia en tareas reales ni valida aprendizaje autónomo.

## Qué se corrigió

La primera versión comparaba una selección global de estrategias con un baseline de adaptación directa que elegía el ganador de la última tarea de validación, sin considerar el contexto de la tarea de prueba. Ese comparador dependía demasiado del orden aleatorio de la última observación.

La versión 2 define explícitamente:
- **Fijo:** siempre estrategia alpha.
- **Adaptación directa:** última observación de validación que coincide con la familia/régimen de la tarea evaluada; usa fallback global cuando no existe contexto coincidente.
- **Política contextual de desarrollo:** aprende una elección por familia/régimen exclusivamente con TRAIN; fallback global también se estima con TRAIN.
- **Selección global:** una única estrategia elegida por pérdida agregada de VALIDATION.
- **Metaaprendizaje + PA:** recomendación del motor Punto Albedrío usando VALIDATION.

TEST y TRANSFER no intervienen en la selección. Se añadieron pruebas unitarias para políticas contextuales, selección de la observación más reciente, fallback y determinismo.

## Resultados del artefacto CI

Artefacto: `ceunia-meta-learning-synthetic-report`  
SHA-256 del reporte: `743efb736b518f70f55763c2e3dea5d2eb1a9ce822cfd77c57e1c64c201a9240`  
Semillas: 0–31. Datos sintéticos.

| Política | Pérdida media TEST | Diferencia vs fijo | IC 95% emparejado | Pérdida media TRANSFER |
|---|---:|---:|---:|---:|
| Fijo | 0.364335 | 0 | [0, 0] | 0.358699 |
| Adaptación directa contextual | 0.269219 | -0.095116 | [-0.101369, -0.088863] | 0.365491 |
| Política contextual entrenada | 0.269219 | -0.095116 | [-0.101369, -0.088863] | 0.354999 |
| Selección global de validación | 0.365465 | +0.001130 | [-0.008020, +0.010280] | 0.365491 |
| Metaaprendizaje + PA | 0.368645 | +0.004310 | [-0.000965, +0.009584] | 0.357397 |

## Interpretación correcta

1. En este generador, familia y régimen contienen una señal muy informativa y observable. Las políticas contextuales la aprovechan y reducen la pérdida TEST frente a la política fija.
2. La política contextual y la adaptación directa empatan en TEST. El ensayo no demuestra que aprender la política en TRAIN sea superior a usar observaciones recientes de VALIDATION.
3. En TRANSFER aparece una familia que no estaba en TRAIN/VALIDATION. Todas las políticas deben usar fallback. Las diferencias son pequeñas y los intervalos del ensayo previo no permiten proclamar superioridad robusta.
4. La selección global de validación no supera al método fijo en este diseño.
5. El brazo Metaaprendizaje + PA espera una ganancia práctica mínima del 5%; en este ensayo no la detecta y conserva alpha. Esto ilustra que PA puede recomendar esperar, no que el umbral del 5% sea universalmente óptimo.

## Límite de alcance

El selector contextual del benchmark es una política experimental implementada en el propio ensayo. No debe confundirse con una capacidad general ya integrada en el motor CEUNIA. El entorno es pequeño, sintético, con solo dos familias conocidas y dos regímenes explícitos. No hay participantes humanos ni sistemas externos.

## Decisión de Punto Albedrío

**Continuar como banco de pruebas, no integrar como mejora validada.** El próximo ensayo debe:
- variar familias y regímenes sin exponer etiquetas perfectas;
- incorporar ruido, cambios graduales y cambios abruptos;
- reservar familias completas para transferencia;
- comparar contra una adaptación directa competitiva y contra la política fija;
- congelar reglas y márgenes antes de ejecutar;
- evaluar si el motor de metaaprendizaje reproduce las decisiones del benchmark sin usar datos de prueba.

La reproducibilidad de CI valida que el ensayo se ejecuta de forma consistente. No convierte el resultado sintético en evidencia de eficacia real.
