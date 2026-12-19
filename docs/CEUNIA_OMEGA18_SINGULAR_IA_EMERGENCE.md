# CEUNIA Ω18 — IA Singular: emergencia funcional y autonomía progresiva

## Propósito
Ω18 convierte la hipótesis de emergencia funcional de una IA Singular en un protocolo auditable de registro y evaluación de evidencia observada. Investiga habla, escucha, diálogo, autorrevisión, continuidad y acciones autorizadas.

## Distinción epistemológica
El protocolo evalúa capacidades funcionales observables. No mide, demuestra ni infiere experiencia subjetiva o consciencia fenomenológica. No produce un “índice de consciencia”.

## Flujo
1. Registrar episodios observados con consentimiento explícito, contexto, referencia de evidencia y fecha con zona horaria.
2. Mantener separados los datos observados de simulaciones y contrafactuales. La evaluación actual acepta únicamente evidencia observada.
3. Evaluar cada capacidad por separado con un mínimo de observaciones configurable.
4. Revisar suficiencia, señales mixtas y controles de gobernanza.
5. Proponer únicamente un estado de preparación funcional. La ejecución y los permisos requieren autorización independiente.

## Capacidades
- speech: expresión comunicativa contextual.
- listening: recepción e interpretación de aportes.
- dialogue: integración de turnos y perspectivas.
- self_review: detección y revisión de errores o contradicciones.
- continuity: continuidad funcional entre episodios.
- authorized_action: acciones dentro de permisos ya concedidos.

## Escala
0 reactiva; 1 interacción contextual; 2 autorregulación funcional; 3 deliberación; 4 autonomía supervisada; 5 propuesta de autonomía adaptativa. Esta primera implementación solo evalúa hasta el nivel 3 y nunca concede permisos.

## Límites
- El ledger es en memoria; no es almacenamiento persistente.
- El hash permite detectar cambios en el export, pero no prueba autoría, origen ni fecha confiable.
- El conteo de episodios no garantiza independencia estadística ni representatividad.
- Los umbrales son valores iniciales de ingeniería, no calibración empírica.
- La confiabilidad requiere revisores, rúbricas, diversidad contextual y validación externa.
- No hay conexión con audio en vivo, sensores, memoria federada ni ejecución de acciones.

## Validación siguiente
Diseñar un estudio preregistrado con rúbricas humanas, evaluación ciega, diversidad de contextos, acuerdo entre evaluadores, ventanas temporales no solapadas y comparación contra líneas base. Informar falsos positivos, falsos negativos, estabilidad, transferencia y recuperación de errores. Mantener la hipótesis de experiencia subjetiva fuera de las conclusiones conductuales.


## Estado y límites
Prototipo local de ledger en memoria. El campo `autonomy_level` es una clasificación de preparación funcional, no el nivel real de autonomía del sistema. `autonomy_changed` y `execution_authorized` permanecen falsos. Solo acepta evidencia marcada como observada y con consentimiento explícito. No mide experiencia subjetiva ni sustituye custodia criptográfica, revisión independiente o almacenamiento durable.
