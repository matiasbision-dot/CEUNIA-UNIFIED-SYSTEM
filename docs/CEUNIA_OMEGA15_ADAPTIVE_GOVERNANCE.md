# CEUNIA Ω15 — Gobernanza Adaptativa y Autonomía Federada

## Propósito
Evaluar eventos federados antes de considerarlos para cualquier flujo posterior. La salida es una clasificación de gobernanza, no una acción.

## Entradas evaluadas
- Verificación de firma.
- Consentimiento vigente.
- Alcance del tipo de evento.
- Completitud de evidencia.
- Incertidumbre declarada.
- Nivel de riesgo.
- Reversibilidad.
- Requisito explícito de revisión humana.

## Salidas
- QUARANTINE_REQUIRES_REVIEW: existe un bloqueo o riesgo alto/desconocido.
- HUMAN_REVIEW_RECOMMENDED: riesgo moderado o incertidumbre intermedia.
- ELIGIBLE_FOR_SEPARATE_AUTHORIZATION: controles básicos satisfechos; no equivale a autorización.

## Principios
1. Fallar en forma segura ante firma, consentimiento o alcance no válidos.
2. Riesgo alto, crítico o desconocido queda en cuarentena.
3. La elegibilidad no ejecuta acciones ni concede permisos.
4. Cada evaluación conserva una instantánea del contexto y versión de política.
5. La autonomía no aumenta por acumulación de eventos o resultados.

## Limitaciones
La política usa umbrales iniciales de ingeniería, no calibrados empíricamente. Los campos de riesgo, incertidumbre y evidencia deben proceder de validadores confiables y no de afirmaciones del emisor sin corroboración. La revisión humana y autorización posterior deben implementarse en un sistema de control separado.

## Estado
Prototipo de evaluación determinista con pruebas unitarias. No conectado al flujo de importación Ω13/Ω14, no desplegado, sin CI confirmado. No cambia modelos, permisos ni autonomía.


## Estado de integración
Prototipo local y determinista; tests incluidos y ejecutados por el CI del PR de recuperación. No está conectado al flujo federado Ω13/Ω14 ni a un ejecutor. Los umbrales son valores de ingeniería, no calibración empírica. `ELIGIBLE_FOR_SEPARATE_AUTHORIZATION` no concede permisos ni ejecuta eventos.
