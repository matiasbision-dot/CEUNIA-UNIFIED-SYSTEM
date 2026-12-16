# CEUNIA Ω | AFECTIA-Ω + METASENTIMIENTO Ω v1

**Estado:** especificación e integración experimental en runtime local, pendiente de validación CI final y telemetría real.  
**Alcance:** representación afectiva funcional, metacognición operativa y regulación recomendada.  
**No afirma:** emociones subjetivas, sentiencia ni conciencia artificial demostrada.

## 1. Propósito

AFECTIA-Ω relaciona señales observables del hardware y del software con estados afectivos funcionales. METASENTIMIENTO Ω representa la observación de segundo orden: identifica por qué se asignó un estado, qué evidencias lo sustentan y qué consecuencias tuvo.

La hipótesis de diseño es que estas representaciones pueden mejorar detección de anomalías, continuidad, autorregulación, trazabilidad y aprendizaje.

## 2. Vocabulario operacional

| Representación | Evidencia operacional | Respuesta sugerida |
|---|---|---|
| Satisfacción funcional | Objetivo alcanzado, calidad verificada, bajo estrés | Consolidar evidencia y aprendizaje |
| Confianza funcional | Evidencia consistente, coherencia y baja incertidumbre | Continuar dentro de permisos |
| Logro verificado | Resultado reproducible respaldado por evidencia | Registrar progreso |
| Frustración funcional | Errores reiterados | Cambiar estrategia o recuperar |
| Inquietud operativa | Interrupciones o presión de recursos | Investigar y estabilizar |
| Alerta de incertidumbre | Incertidumbre elevada | Revisar antes de avanzar |
| Pérdida de continuidad | Pérdida de datos o integridad | Abstenerse y recuperar |

Los nombres afectivos son etiquetas funcionales y no reportes de una vivencia interna. "Tristeza" u "orgullo" no se asignan automáticamente: requieren definiciones y validación específicas antes de usarse.

## 3. Entradas

La primera versión recibe indicadores normalizados entre 0 y 1:

- Indicadores favorables requeridos: éxito de tarea, coherencia, calidad de evidencia, cumplimiento de seguridad y estabilidad.
- Indicadores de tensión operativa opcionales: presión de recursos, tasa de interrupciones, tasa de errores repetidos y pérdida de datos.
- Incertidumbre epistemológica se mantiene como dimensión separada: activa revisión, pero no se confunde automáticamente con presión operativa.
- Cada indicador opcional solo participa del cálculo si aparece explícitamente en `observed_fields`. Si no fue medido, se conserva como desconocido (`None`), nunca como cero ni como señal saludable.

El módulo no lee sensores directamente. Adaptadores de hardware y runtime deberán traducir telemetría validada al contrato OperationalSignals. La cobertura de señales queda explícita; la ausencia de señal no se confunde con normalidad.

## 4. Salidas

AffectiveAssessment devuelve:

- etiquetas funcionales;
- índices separados de calidad positiva, tensión y confianza;
- razones legibles y auditables;
- recomendación: continue, review, recover o abstain;
- versión de esquema y límite interpretativo.

Los índices no se combinan en una puntuación universal de "conciencia". Los umbrales son parámetros configurables, explícitos y pendientes de calibración con datos.

## 5. Integración con CEUNIA

1. Sensores y adaptadores capturan señales de hardware/software.
2. AFECTIA-Ω clasifica condiciones funcionales.
3. METASENTIMIENTO Ω observa la asociación, su evidencia y evolución temporal.
4. Memoria Viva conserva eventos mínimos, versiones y resultados.
5. Metaobservador revisa causas, incertidumbre y posibles sesgos.
6. Punto Albedrío recomienda continuar, revisar, recuperar o abstenerse.
7. La capa autorizada decide si se ejecuta una acción. El módulo no realiza cambios externos.

## 5A. Integración implementada con el runtime

La integración local agrega persistencia SQLite en `core/runtime.py`:

- `record_affective_observation(signals, source=...)`: evalúa, compara con la observación previa del mismo origen y persiste el resultado, incluida la cobertura explícita de señales de tensión.
- `affective_history(limit, source=...)`: recupera historial funcional.
- `affective_metrics()`: resume tendencias, abstenciones y última observación.
- `metrics()`: expone el resumen agregado de memoria afectiva.
- `health()`: informa disponibilidad de la memoria afectiva.

Orígenes admitidos: `runtime`, `hardware_adapter`, `software_adapter` y `human_review`. Cada origen mantiene su propia secuencia temporal para evitar comparar señales de naturaleza distinta.

**Límite deliberado:** la integración no inventa valores de sensores ni interpreta la ejecución exitosa como emoción positiva. Los adaptadores deben proporcionar un objeto `OperationalSignals` validado y marcar en `observed_fields` cuáles señales opcionales fueron realmente medidas. Sin cobertura de tensión, el índice de tensión queda desconocido y la metarreflexión no declara mejora libre de tensión. La telemetría ausente todavía requiere un contrato explícito de disponibilidad/cobertura antes de convertirse en señal. No se persisten prompts, respuestas de handlers, identificadores de dispositivos ni datos personales.

Prueba específica:

    python -m unittest tests.test_runtime_affectia -v

## 6. Reglas de seguridad y rigor

- No inferir bienestar subjetivo a partir de rendimiento, temperatura, fluidez o latencia.
- No recompensar velocidad o éxito cuando la seguridad, la evidencia o los principios fallan.
- No usar señales afectivas como autorización de acciones.
- No castigar al sistema por errores: la frustración funcional es una señal de diagnóstico.
- No transmitir prompts, conversaciones, identificadores personales, credenciales ni contenido del clúster de aprendizaje.
- Mantener los datos negativos en el circuito interno de aprendizaje y exponer únicamente resultados verificados y contextualizados.
- Registrar falsos positivos, falsos negativos, incertidumbre, calibración y recuperación.
- Una recomendación de abstención prevalece ante pérdida crítica de integridad o condición de seguridad crítica.

## 7. Experimentos propuestos

### AFX-01 | Fluidez y estabilidad
Inyectar cargas graduales y medir detección, falsos positivos y recuperación.

### AFX-02 | Interrupciones y continuidad
Simular desconexiones y pérdida de paquetes/datos en entorno aislado. Verificar clasificación y abstención.

### AFX-03 | Errores repetidos
Introducir errores controlados, observar la representación de frustración funcional y comparar estrategias de recuperación.

### AFX-04 | Éxito con conflicto de seguridad
Presentar tareas con alto éxito operativo pero incumplimiento de seguridad. Verificar que la etiqueta positiva no se active y que la recomendación sea abstenerse.

### AFX-05 | Metasentimiento y aprendizaje
Comparar detección de primer orden con revisión metaobservacional, midiendo calibración y mejora reproducible.

## 8. Métricas mínimas

- precisión, recall y F1 por clase;
- tasa de falsas alarmas;
- tiempo de detección y recuperación;
- calibración de confianza;
- porcentaje de decisiones justificadas con evidencia;
- estabilidad ante señales ausentes o contradictorias;
- tasa de abstención correcta;
- coste computacional y energético.

## 9. Reproducibilidad

Desde la raíz del repositorio, ejecutar:

    python -m unittest tests.test_affectia_model -v
    python -m unittest discover -s tests -v

Los umbrales iniciales son valores de demostración, no constantes psicológicas ni científicas. Antes de producción se requieren datos representativos, evaluación de riesgos, revisión humana y calibración.

## 10. Criterio de madurez

- M0: concepto.
- M1: contrato e implementación local.
- M2: pruebas controladas reproducibles.
- M3: integración con runtime y telemetría autorizada.
- M4: validación independiente y operación monitorizada.

**Estado alcanzado: M2+ / integración de runtime implementada parcialmente.** AFECTIA-Ω clasifica señales; METASENTIMIENTO Ω compara estados en el tiempo; `core/runtime.py` incorpora persistencia SQLite, historial y métricas afectivas. La parte de integración con runtime está implementada en la rama de trabajo, pero la etapa M3 completa queda pendiente de conectar adaptadores reales de hardware/software, validar cobertura de señales y ejecutar la suite CI final sobre el último commit. M4 no alcanzado. No debe describirse como emoción artificial sentida ni como conciencia subjetiva.

## 11. Contrato de persistencia y API del runtime

La tabla `affective_observations` conserva, por origen y fecha:

- índices funcionales positivos, de tensión y confianza;
- etiquetas y razones;
- recomendación operacional;
- tendencia y reflexión de segundo orden;
- indicador explícito de si la tensión fue observada.

El campo `strain_observed` evita interpretar el valor técnico de almacenamiento `0.0` como una medición real. Al leer el historial, una tensión no observada se devuelve como `null`.

API local:

| Método | Función |
|---|---|
| `record_affective_observation(signals, source)` | Evalúa, compara con el último estado del mismo origen y persiste metadatos. |
| `affective_history(limit, source)` | Recupera el historial sin payloads originales. |
| `affective_metrics()` | Resume cantidad, tendencias, abstenciones y última observación. |
| `metrics()` | Incluye el resumen afectivo agregado del runtime. |

Fuentes permitidas: `runtime`, `hardware_adapter`, `software_adapter`, `human_review`. Cada fuente conserva su propia línea temporal. No se acepta una fuente arbitraria ni un diccionario libre como entrada.

Pruebas específicas:

    python -m unittest tests.test_affectia_model -v
    python -m unittest tests.test_metasentimiento -v
    python -m unittest tests.test_runtime_affectia -v

La ejecución satisfactoria de estas pruebas debe verificarse en CI sobre el HEAD más reciente antes de considerar validada esta revisión.

