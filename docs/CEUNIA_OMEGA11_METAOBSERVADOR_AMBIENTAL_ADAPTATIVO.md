# CEUNIA Ω11 — Metaobservador Ambiental Adaptativo (MAA) v0.1

**Estado:** especificación técnica y prototipo determinista para revisión. No está conectado a un entorno real, no ha sido validado con participantes y no autoriza un piloto.  
**Implementación:** `ceunia/environment_observer.py`  
**Pruebas:** `tests/test_environment_observer.py`

## 1. Propósito

El MAA observa un conjunto cerrado de señales técnicas del entorno para detectar condiciones normales, degradadas o críticas. Devuelve una observación estructurada, sus razones, una recomendación de pausa/continuidad y una huella SHA-256 del contenido.

La pregunta experimental Ω11 es el valor incremental de HUMAN_AI_ENVIRONMENT frente a HUMAN_AI. Para que esa comparación tenga interpretación, el MAA debe ser una intervención definida, estable y auditable, no una etiqueta genérica.

## 2. Señales admitidas en v0.1

| Señal | Tipo | Interpretación |
|---|---|---|
| latency_ms | Número finito >= 0 | Latencia de servicio |
| available | Booleano | Disponibilidad del servicio |
| error_count | Entero >= 0 | Errores técnicos observados en la ventana declarada |
| connection_lost | Booleano | Pérdida de conexión detectada |
| observed_at | Fecha/hora con zona | Momento de observación |

La fuente está restringida a `declared_technical_telemetry`. El módulo rechaza fuentes no declaradas. No admite pulsaciones, capturas de pantalla, audio, ubicación, contenido de mensajes, identidad ni inferencias sobre personas.

## 3. Lógica de decisión

Los umbrales son valores de configuración iniciales del prototipo, no umbrales empíricamente validados:
- latencia de advertencia: 1.500 ms;
- latencia crítica: 5.000 ms;
- errores de advertencia: 1;
- errores críticos: 3.

Clasificación:
- NORMAL: no se activa ningún umbral. Recomienda continuar dentro de permisos existentes.
- DEGRADED: se activa al menos una advertencia. Recomienda pausar y solicitar revisión humana.
- CRITICAL: disponibilidad falsa, conexión perdida, latencia crítica o errores críticos. Recomienda detener y solicitar revisión humana.

Los umbrales deben calibrarse con ensayos técnicos autorizados y congelarse antes del estudio. No deben optimizarse después de ver resultados humanos.

## 4. Punto Albedrío y límites de acción

El MAA aplica una pausa deliberativa técnica: identifica señales, compara con una política declarada, explicita incertidumbre operacional y devuelve una recomendación.

**No ejecuta acciones.** No reinicia servicios, cambia modelos, altera prompts, redirige tráfico, contacta participantes, cambia permisos ni amplía autonomía. `execution=NOT_EXECUTED` y `permission_change=NONE` son invariantes del resultado.

La decisión de pausar, reanudar o detener corresponde a un responsable humano autorizado. El operador puede detener la sesión independientemente del resultado del MAA.

## 5. Registro y reproducibilidad

Cada observación registra:
- esquema y hora de observación;
- señales técnicas admitidas;
- versión de política y umbrales;
- clasificación, advertencias y condiciones críticas;
- recomendación;
- estado de ejecución y permisos;
- indicador de que no se recolectaron datos personales;
- SHA-256 del payload canónico previo a incorporar el propio hash.

El hash permite verificar integridad del contenido, no autenticidad de la fuente, veracidad de la telemetría ni validez de la inferencia. En producción experimental, la fuente de telemetría, ventana de agregación, reloj, sincronización, retención y controles de acceso requieren especificación adicional.

## 6. Rol dentro de las condiciones Ω11

- HUMAN_AI: no recibe la capa de observación/recomendación ambiental del MAA.
- HUMAN_AI_ENVIRONMENT: recibe la misma colaboración humano–IA más el MAA definido, dentro de límites y con revisión humana.
- HUMAN_ONLY: permanece sin asistencia de IA.
- AI_ONLY: referencia técnica separada.

Para aislar el efecto incremental, modelo, interfaz base, instrucciones, materiales, permisos y tiempos deben mantenerse constantes entre HUMAN_AI y HUMAN_AI_ENVIRONMENT, salvo la intervención MAA preespecificada. Registrar cualquier desviación.

## 7. Límites y pendientes

Antes de cualquier piloto:
- definir la ventana temporal y origen técnico de cada señal;
- verificar que las señales sean necesarias y no contengan datos personales;
- calibrar y justificar umbrales mediante ensayo técnico;
- decidir cómo se muestra la recomendación al participante/operador;
- definir protocolo humano de pausa, reanudación y parada;
- evaluar fallos de sensor, datos faltantes, reloj y manipulación;
- congelar versión, código, política y hash;
- completar revisiones estadísticas, éticas, legales y de privacidad.

**Estado del piloto: NO INICIAR.** El prototipo es una prueba de lógica local; no es un sistema ambiental desplegado, no demuestra beneficio ni constituye validación humana.
