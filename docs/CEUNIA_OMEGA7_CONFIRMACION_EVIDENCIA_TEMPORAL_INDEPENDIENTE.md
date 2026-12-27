# CEUNIA Ω7 — Confirmación por evidencia temporal independiente

Ω7 agrega una compuerta de confirmación separada del monitor de ventanas. Cada señal positiva debe tener ID único y respetar un intervalo mínimo temporal configurable. Señales demasiado cercanas no incrementan la cuenta de confirmación. Señal negativa reinicia la secuencia.

**Default exploratorio:** 2 evidencias positivas, 60 segundos mínimo entre ellas. No está calibrado ni representa independencia estadística garantizada. Un ID distinto y separación temporal no aseguran independencia causal, especialmente si las señales derivan de datos o ventanas compartidas.

Outputs: pendiente, separación insuficiente, confirmación que solicita revisión humana, o reset/no acción. No ejecuta, no actualiza modelos, no cambia permisos ni autonomía.

Tests sintéticos cubren primera señal, intervalo corto, confirmación temporal, reset negativo, IDs duplicados y timestamps sin zona horaria. Validación real no realizada.
