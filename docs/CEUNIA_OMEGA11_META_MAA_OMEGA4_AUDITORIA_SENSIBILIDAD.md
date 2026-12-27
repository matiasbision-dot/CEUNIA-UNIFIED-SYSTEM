# CEUNIA Ω11 Meta-MAA Ω4: auditoría sintética de sensibilidad a umbrales

**Estado:** análisis reproducible con escenarios sintéticos; no es validación en entorno real.  
**Autonomía:** sin cambios. No se actualiza el predictor ni se ejecutan acciones.

## Pregunta
¿Cómo cambia la señal del monitor Ω3 cuando se modifican conjuntamente los umbrales absoluto y relativo, y cómo responde ante cuatro regímenes controlados?

## Diseño
- Ventana de referencia y ventana reciente: cinco observaciones liquidadas cada una.
- Umbrales relativos: 0,25; 0,50; 1,00.
- Umbrales absolutos: 5; 10; 20 unidades de error.
- Veinte réplicas deterministas por régimen y combinación de umbrales.
- Regímenes: ruido estable, salto abrupto persistente, deterioro gradual y pico transitorio aislado.
- Se registra tasa de alertas, retraso medio de detección cuando corresponde y cantidad de cambios no detectados.

## Interpretación correcta
En el régimen estable, la tasa de alertas es una **tasa de alertas observada en este conjunto sintético**, no una tasa real de falsos positivos. En los regímenes con cambio, las alertas y retrasos describen únicamente estas series simuladas. El pico transitorio permite observar si un umbral puede reaccionar a una anomalía aislada; no representa todas las anomalías posibles.

No se selecciona un umbral de producción a partir de este ensayo. La elección exige distribución de errores y costos de falsas alarmas/no detecciones definidos para el caso de uso, además de evaluación independiente.

## Reproducibilidad
- Script: `experiments/ceunia_omega11_drift_sensitivity.py`
- Reporte: `/tmp/ceunia_omega11_drift_sensitivity_synthetic_report.json`
- Estado esperado: `SYNTHETIC_ONLY_NOT_REAL_ENVIRONMENT_EVIDENCE`

## Límites y gobernanza
No se conecta a sistemas reales, no utiliza datos personales, no inicia el piloto humano, no modifica modelos, permisos ni autonomía. Toda alerta conserva el criterio de Punto Albedrío: pausa y revisión humana, sin ejecución automática.
