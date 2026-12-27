# CEUNIA Ω11 Meta-MAA Ω3: memoria de error y detección descriptiva de deriva

**Estado:** prototipo técnico; ensayo sintético; sin conexión a un entorno real.  
**Autonomía:** sin cambios; toda recomendación de pausa requiere revisión humana.

## Objetivo
Extender la auditoría prequential Ω2 con una comparación temporal explícita de errores ya observados. Ω3 señala posible deterioro sostenido, no infiere causalidad ni declara que un modelo haya dejado de ser válido.

## Método
El módulo ceunia/drift_monitor.py conserva hasta 2 × window_size registros liquidados y compara dos ventanas consecutivas del mismo tamaño: referencia anterior y reciente. La señal requiere muestras completas y superar simultáneamente los umbrales absoluto y relativo del aumento de MAE. Valores iniciales configurables: ventana de cinco, aumento relativo del 50 % y aumento absoluto de 100 unidades.

El error reciente frente al baseline se informa como contexto, pero no activa por sí solo la señal. Si el MAE de referencia es cero, el aumento relativo queda indefinido y esta regla no declara deriva.

## Punto Albedrío predictivo
Si se cruzan ambos umbrales, recomienda PAUSE_AND_REQUEST_HUMAN_REVIEW. En caso contrario recomienda continuar monitorizando dentro de los permisos existentes. No ejecuta acciones, no modifica el predictor, no cambia permisos ni autonomía, no reinicia servicios ni enruta tráfico.

## Límites
- Umbrales iniciales no calibrados empíricamente.
- MAE por ventanas es descriptivo y sensible al tamaño y composición de las ventanas.
- Una señal no demuestra cambio de distribución, causa raíz ni impacto operacional.
- La ausencia de señal no demuestra estabilidad general.
- La demostración es sintética y no constituye evidencia de entorno real ni validación humana.

## Reproducibilidad
Pruebas: tests/test_drift_monitor.py  
Ensayo sintético: experiments/ceunia_omega11_drift_monitor_demo.py  
Reporte: /tmp/ceunia_omega11_drift_monitor_synthetic_report.json  
Estado: SYNTHETIC_ONLY_NOT_REAL_ENVIRONMENT_EVIDENCE

**Regla de gobernanza:** detectar deriva no autoriza adaptación automática. Revisión humana y permisos preexistentes siguen siendo obligatorios.
