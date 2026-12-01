# CEUNIA Ω11 — Meta-MAA v0.1: memoria temporal y pronóstico técnico

**Estado:** prototipo local determinista con datos sintéticos. No conectado a infraestructura real. No validado operacionalmente ni con participantes. No autoriza piloto.

## Propósito

Extender el Metaobservador Ambiental (MAA v0.1) con una memoria temporal acotada, detección de degradación persistente y pronóstico técnico explicable. La pregunta experimental permanece: estimar el valor incremental de HUMAN_AI_ENVIRONMENT frente a HUMAN_AI.

## Componentes

- **Memoria temporal:** conserva hasta N observaciones MAA, en orden cronológico estricto. La ventana se limita por configuración y descarta las observaciones más antiguas al superar el máximo.
- **Detección de persistencia:** cuenta observaciones consecutivas DEGRADED o CRITICAL. Al alcanzar el umbral configurado, eleva la recomendación a PAUSE_AND_REQUEST_HUMAN_REVIEW. Una observación NORMAL reinicia la secuencia.
- **Pronóstico:** mediana móvil de latencia sobre las últimas K observaciones. La dispersión se estima como 1,4826 × MAD (desviación absoluta mediana). La banda mostrada es descriptiva, no un intervalo probabilístico ni una garantía de cobertura.
- **Evaluación posterior:** permite comparar un pronóstico puntual ya emitido con la latencia observada después, informando error absoluto y firmado. No calcula eficacia ni demuestra mejora operacional.

## Parámetros configurables

| Parámetro | Valor inicial | Límite |
|---|---:|---|
| history_limit | 12 | Entero positivo |
| forecast_window | 5 | No puede superar history_limit |
| persistence_count | 3 | No puede superar history_limit |

Los valores son parámetros iniciales de software, no umbrales validados. Deben justificarse y congelarse antes de cualquier experimento humano.

## Contrato de seguridad

El módulo solo acepta objetos EnvironmentSignals ya validados por MAA v0.1. Rechaza marcas temporales repetidas o fuera de orden. No incorpora contenido humano, identidad, ubicación, audio, imágenes ni inferencias sobre personas.

Invariantes de salida:
- execution = NOT_EXECUTED
- permission_change = NONE
- autonomy_change = NONE
- personal_data_collected = false

El resultado es una recomendación informativa. No pausa servicios, no reanuda procesos, no modifica modelos, prompts, tráfico ni permisos. La decisión operativa sigue bajo responsabilidad humana autorizada.

## Validación y límites

Las pruebas cubren memoria acotada, mediana móvil, persistencia, reinicio tras NORMAL, orden temporal, evaluación de error y ausencia de acciones. La demostración usa una secuencia sintética determinista.

**No se afirma** precisión predictiva, calibración estadística, detección temprana fiable, beneficio humano, validez externa ni conciencia subjetiva. Para evaluar pronósticos en el futuro se deberá conservar cada predicción antes del resultado observado y reportar MAE, sesgo, cobertura empírica de bandas y rendimiento frente a una referencia simple, sobre datos independientes.

## Estado Ω11

- Meta-MAA v0.1: prototipo y pruebas automatizadas propuestos en PR Draft.
- MAA conectado a entorno real: NO.
- Datos humanos recolectados: NO.
- Piloto humano autorizado: NO.
- Estado del piloto: **NO INICIAR**.

La memoria temporal y el pronóstico no cambian la autorización ni el nivel de autonomía del sistema.
