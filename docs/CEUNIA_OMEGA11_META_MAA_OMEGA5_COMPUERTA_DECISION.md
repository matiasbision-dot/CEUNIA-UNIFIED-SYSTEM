# CEUNIA Ω11 Meta-MAA Ω5: compuerta conservadora de decisión

**Estado:** prototipo lógico con demostración sintética; no validado en operación real.  
**Autonomía:** sin cambios. No ejecuta acciones ni modifica modelos o permisos.

## Propósito
Agregar una compuerta entre la señal descriptiva Ω3 y la recomendación de revisión humana. La compuerta reduce reacciones ante una única señal y explicita una zona de incertidumbre.

## Reglas
1. Una señal positiva aislada produce `PENDING_CONFIRMATION` y recomienda esperar, sin acción automática.
2. Dos señales positivas consecutivas producen `CONFIRMED_SIGNAL_REQUIRES_HUMAN_REVIEW` y solicitan revisión humana.
3. Una señal negativa reinicia el contador de confirmación.
4. Si no hay deriva confirmada pero el aumento absoluto o relativo alcanza el 80 % de su umbral correspondiente, produce `UNCERTAIN_HOLD` y recomienda reunir más observaciones.
5. Si no hay señal ni proximidad a umbral, continúa la monitorización dentro de los permisos existentes.

## Interpretación y límites
La confirmación consecutiva no garantiza persistencia causal: ventanas móviles solapadas pueden mantener una señal positiva después de un pico aislado. La compuerta solo filtra señales del monitor; no reemplaza un análisis de datos ni determina la causa del cambio. El 80 % y las dos confirmaciones son parámetros exploratorios, no calibrados para producción.

La demostración sintética verifica el flujo lógico, no tasas reales de falsas alarmas, omisiones ni beneficios operativos.

## Reproducibilidad
- Módulo: `ceunia/drift_decision_gate.py`
- Pruebas: `tests/test_drift_decision_gate.py`
- Ensayo: `experiments/ceunia_omega11_drift_decision_gate_demo.py`
- Reporte: `/tmp/ceunia_omega11_drift_decision_gate_synthetic_report.json`

**Gobernanza:** toda señal confirmada solo recomienda revisión humana. `execution=NOT_EXECUTED`, `model_updated=false`, `permission_change=NONE`, `autonomy_change=NONE`.
