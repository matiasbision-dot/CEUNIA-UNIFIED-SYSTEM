# CEUNIA Ω6 — Integración Monitor → Compuerta

## Objetivo
Conectar el monitor de deriva descriptivo con la compuerta conservadora Ω5 mediante un adaptador explícito, manteniendo separación entre observación y decisión.

## Flujo
1. El monitor calcula estado, aumento absoluto/relativo y `drift_detected`.
2. `DriftMonitorGateAdapter` valida la forma mínima del resultado.
3. Reenvía la señal a `DriftDecisionGate`, usando los umbrales declarados en `DriftPolicy`.
4. La compuerta emite `PENDING_CONFIRMATION`, `UNCERTAIN_HOLD`, `NO_ACTIONABLE_SIGNAL` o `CONFIRMED_SIGNAL_REQUIRES_HUMAN_REVIEW`.

## Invariantes
- No ejecuta acciones.
- No actualiza modelos.
- No modifica permisos ni autonomía.
- No recoge ni requiere datos personales.
- Solo señales locales/sintéticas; requiere validación específica antes de cualquier uso real.

## Pruebas
Se añaden pruebas de historial insuficiente, deriva persistente con confirmación, reset tras señal negativa y rechazo de entrada malformada. Las pruebas son técnicas/sintéticas y no calibran umbrales ni prueban desempeño en producción.

## Limitación importante
Las ventanas del monitor se solapan. Dos señales consecutivas no son evidencia independiente de persistencia ni de causa. Una anomalía aislada puede influir en más de una ventana y producir confirmación. Ω6 conecta componentes, pero no elimina esta limitación; el comportamiento se conserva como riesgo explícito y requiere un diseño de confirmación que considere independencia temporal o datos no solapados antes de cualquier uso operativo.
