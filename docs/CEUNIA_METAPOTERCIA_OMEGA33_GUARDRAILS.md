# CEUNIA Ω3.3: instrumentación de guardrails

## Propósito
Este experimento instrumenta el benchmark sintético MetaPotercia para obtener proxies explícitos de costo incremental, riesgo de desempeño e inercia de respuesta, sin inferirlos de MAE agregado.

## Definiciones operacionales
- **Costo incremental:** máximo entre cero y el overhead medio pareado de tiempo de ejecución candidato/Core por semilla. Es sensible al entorno y necesita repetición/estabilidad.
- **Riesgo:** CVaR95 de la cola de deterioro en ganancia relativa de MAE por semilla, truncado a [0,1] para respetar el contrato Ω3.2. Es riesgo de desempeño dentro de este benchmark, no un modelo integral de seguridad.
- **Inercia:** demora de respuesta a un cambio sintético conocido dividida por la ventana de detección de 12 pasos. Un cambio no detectado recibe la ventana completa. En familias sin cambios conocidos, la inercia queda indefinida, nunca se imputa cero.

## Gobernanza
La salida genera un resumen por familia/candidato compatible con el contrato de datos Ω3.2. Los valores no se convierten en autorización. Los campos indefinidos provocan abstención. La ejecución produce evidencia sintética, no eficacia real.

## Reproducibilidad
Ejecutar:
```bash
python experiments/CEUNIA_METAPOTERCIA_OMEGA33_GUARDRAIL_RUNNER.py --seeds 2000 --steps 520 --out artifacts/omega33_guardrails
```
El runner conserva resultados por episodio, evidencia agregada y definiciones/limitaciones en JSON. Bootstrap de 20.000 remuestreos por semilla independiente.

## Limitaciones
- El costo de pared varía por runner/host; repetir ejecuciones y reportar hardware/runtime.
- CVaR95 resume cola de pérdida predictiva, no riesgo operacional amplio.
- La inercia depende de la definición de evento y ventana; no generalizar fuera del generador.
- Smooth no tiene eventos de cambio etiquetados, por lo que la inercia no se puede estimar con esta definición.
- Solo un benchmark sintético, sin validación externa.
